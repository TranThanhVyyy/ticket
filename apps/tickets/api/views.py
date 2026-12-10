from functools import partial
from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.tickets.dashboard import get_dashboard_summary
from apps.tickets.forms import AttachmentForm
from apps.tickets.models import Category, Comment, Ticket, TicketExportJob
from apps.tickets.services import queue_ticket_change_email
from apps.tickets.tasks import generate_ticket_export

from .permissions import IsAgentOrManager, IsManager
from .serializers import (
    AssignmentSerializer,
    AttachmentSerializer,
    CategorySerializer,
    CommentSerializer,
    TicketSerializer,
    UserSummarySerializer,
)


class TicketPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class TicketViewSet(viewsets.ModelViewSet):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = TicketPagination

    def get_queryset(self):
        if not hasattr(self.request, "user") or not getattr(
            self.request.user, "is_authenticated", False
        ):
            return Ticket.objects.none()
        queryset = (
            Ticket.objects.select_related("category", "assignee", "created_by")
            .prefetch_related("comments__author", "attachments")
            .all()
        )
        if self.request.user.role == User.Role.CUSTOMER:
            queryset = queryset.filter(created_by=self.request.user)

        search = self.request.query_params.get("q", "").strip()
        ticket_status = self.request.query_params.get("status", "")
        priority = self.request.query_params.get("priority", "")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(category__name__icontains=search)
            )
        if ticket_status:
            queryset = queryset.filter(status=ticket_status)
        if priority:
            queryset = queryset.filter(priority=priority)
        return queryset

    def get_permissions(self):
        if self.action in ["destroy", "assign"]:
            permission_classes = [IsManager]
        elif self.action == "resolve":
            permission_classes = [IsAgentOrManager]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def get_serializer(self, *args, **kwargs):
        serializer = super().get_serializer(*args, **kwargs)
        if self.action == "create" or (
            self.action in ["update", "partial_update"]
            and getattr(
                getattr(self.request, "user", None),
                "role",
                None,
            )
            == User.Role.CUSTOMER
        ):
            serializer.fields.pop("status", None)
            serializer.fields.pop("assignee_id", None)
        return serializer

    def perform_create(self, serializer):
        ticket = serializer.save(created_by=self.request.user)
        queue_ticket_change_email(ticket.pk, self.request.user.pk, "được tạo mới")

    def perform_update(self, serializer):
        ticket = serializer.save()
        queue_ticket_change_email(
            ticket.pk,
            self.request.user.pk,
            "thông tin ticket được cập nhật",
        )

    @action(detail=True, methods=["post"])
    def comments(self, request, pk=None):
        ticket = self.get_object()
        if ticket.status == Ticket.Status.CLOSED:
            return Response(
                {"detail": "Không thể bình luận trên ticket đã đóng."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = Comment.objects.create(
            ticket=ticket,
            author=request.user,
            content=serializer.validated_data["content"],
        )
        queue_ticket_change_email(ticket.pk, request.user.pk, "có bình luận mới")
        return Response(
            CommentSerializer(comment, context=self.get_serializer_context()).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["post"],
        parser_classes=[MultiPartParser, FormParser],
    )
    def attachments(self, request, pk=None):
        ticket = self.get_object()
        if ticket.status == Ticket.Status.CLOSED:
            return Response(
                {"detail": "Ticket đã đóng, không thể đính kèm tệp."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        form = AttachmentForm(data=request.data, files=request.FILES)
        if not form.is_valid():
            return Response(
                form.errors.get_json_data(),
                status=status.HTTP_400_BAD_REQUEST,
            )
        attachment = form.save(commit=False)
        attachment.ticket = ticket
        attachment.save()
        return Response(
            AttachmentSerializer(
                attachment, context=self.get_serializer_context()
            ).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        ticket = self.get_object()
        if ticket.status == Ticket.Status.CLOSED:
            return Response(
                {"detail": "Không thể gán ticket đã đóng."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = AssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket.assignee = serializer.validated_data["assignee_id"]
        ticket.status = Ticket.Status.IN_PROGRESS
        ticket.save(update_fields=["assignee", "status", "updated_at"])
        queue_ticket_change_email(ticket.pk, request.user.pk, "được giao xử lý")
        return Response(
            TicketSerializer(ticket, context=self.get_serializer_context()).data
        )

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        if request.user.role == User.Role.AGENT and ticket.assignee_id != request.user.pk:
            return Response(
                {"detail": "Nhân viên chỉ được xử lý ticket được giao cho mình."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if ticket.status != Ticket.Status.IN_PROGRESS:
            return Response(
                {"detail": "Chỉ ticket đang được xử lý mới có thể chuyển sang Đã xử lý."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ticket.status = Ticket.Status.RESOLVED
        ticket.save(update_fields=["status", "updated_at"])
        queue_ticket_change_email(ticket.pk, request.user.pk, "đã được xử lý")
        return Response(
            TicketSerializer(ticket, context=self.get_serializer_context()).data
        )

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        ticket = self.get_object()
        is_creator = ticket.created_by_id == request.user.id
        is_manager = request.user.role == User.Role.MANAGER
        if not (is_creator or is_manager):
            return Response(
                {"detail": "Chỉ người tạo ticket hoặc quản lý mới được đóng ticket."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if ticket.status != Ticket.Status.RESOLVED:
            return Response(
                {
                    "detail": "Chỉ có thể đóng ticket khi ticket đã ở trạng thái Đã xử lý."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        ticket.status = Ticket.Status.CLOSED
        ticket.save(update_fields=["status", "updated_at"])
        queue_ticket_change_email(ticket.pk, request.user.pk, "đã được đóng")
        return Response(
            TicketSerializer(ticket, context=self.get_serializer_context()).data
        )


class CategoryListView(ListAPIView):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]


class AgentListView(ListAPIView):
    serializer_class = UserSummarySerializer
    permission_classes = [IsManager]

    def get_queryset(self):
        return User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.MANAGER]
        ).order_by("username")


class DashboardSummaryView(APIView):
    permission_classes = [IsManager]

    def get(self, request):
        return Response(get_dashboard_summary())


class TicketExportCreateView(APIView):
    permission_classes = [IsManager]

    def post(self, request):
        job = TicketExportJob.objects.create(requested_by=request.user)
        transaction.on_commit(partial(generate_ticket_export.delay, str(job.pk)))
        return Response(
            {
                "id": str(job.pk),
                "status": job.status,
                "status_url": f"/api/exports/tickets/{job.pk}/",
                "download_url": None,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class TicketExportDetailView(APIView):
    permission_classes = [IsManager]

    def get(self, request, pk):
        job = get_object_or_404(
            TicketExportJob,
            pk=pk,
            requested_by=request.user,
        )
        return Response(
            {
                "id": str(job.pk),
                "status": job.status,
                "error": job.error_message or None,
                "download_url": (
                    f"/api/exports/tickets/{job.pk}/download/"
                    if job.status == TicketExportJob.Status.COMPLETED
                    else None
                ),
            }
        )


class TicketExportDownloadView(APIView):
    permission_classes = [IsManager]

    def get(self, request, pk):
        job = get_object_or_404(
            TicketExportJob,
            pk=pk,
            requested_by=request.user,
        )
        if job.status != TicketExportJob.Status.COMPLETED or not job.file_name:
            return Response(
                {"detail": "Tệp xuất chưa sẵn sàng."},
                status=status.HTTP_409_CONFLICT,
            )

        export_root = Path(settings.PRIVATE_EXPORT_ROOT).resolve()
        file_name = Path(job.file_name)
        if file_name.name != job.file_name:
            raise Http404
        export_path = (export_root / file_name).resolve()
        if export_path.parent != export_root:
            raise Http404
        try:
            stream = export_path.open("rb")
        except FileNotFoundError as exc:
            raise Http404 from exc

        return FileResponse(
            stream,
            as_attachment=True,
            filename=job.file_name,
            content_type=(
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            ),
        )
