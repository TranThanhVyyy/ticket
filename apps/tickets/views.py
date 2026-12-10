from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from apps.accounts.mixins import RoleRequiredMixin
from apps.accounts.models import User

from .dashboard import get_dashboard_summary
from .forms import AttachmentForm, CommentForm, TicketCreateForm, TicketUpdateForm
from .models import Ticket
from .services import queue_ticket_change_email


class TicketQuerysetMixin:
    """Đảm bảo khách hàng chỉ truy vấn được ticket của chính mình, tránh lỗi IDOR."""

    def get_queryset(self):
        qs = Ticket.objects.select_related("category", "assignee", "created_by")
        if self.request.user.role == User.Role.CUSTOMER:
            return qs.filter(created_by=self.request.user)
        return qs


# 1. READ (List)
class TicketListView(LoginRequiredMixin, TicketQuerysetMixin, ListView):
    model = Ticket
    paginate_by = 20
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"

    def get_template_names(self):
        if self.request.headers.get("HX-Request") == "true":
            return ["tickets/partials/ticket_table.html"]
        return [self.template_name]

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "")
        priority = self.request.GET.get("priority", "")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(category__name__icontains=search)
            )
        if status:
            queryset = queryset.filter(status=status)
        if priority:
            queryset = queryset.filter(priority=priority)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Ticket.Status.choices
        context["priority_choices"] = Ticket.Priority.choices
        context["filters"] = {
            "q": self.request.GET.get("q", ""),
            "status": self.request.GET.get("status", ""),
            "priority": self.request.GET.get("priority", ""),
        }
        return context


# 2. READ (Detail)
class TicketDetailView(LoginRequiredMixin, TicketQuerysetMixin, DetailView):
    model = Ticket
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comment_form"] = CommentForm()
        context["attachment_form"] = AttachmentForm()
        context["agents"] = User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.MANAGER]
        )
        return context


# 3. CREATE
class TicketCreateView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketCreateForm
    template_name = "tickets/ticket_form.html"
    success_url = reverse_lazy("tickets:list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Tạo ticket thành công!")
        response = super().form_valid(form)
        queue_ticket_change_email(
            self.object.pk,
            self.request.user.pk,
            "được tạo mới",
        )
        return response


# 4. UPDATE
class TicketUpdateView(LoginRequiredMixin, TicketQuerysetMixin, UpdateView):
    model = Ticket
    form_class = TicketUpdateForm
    template_name = "tickets/ticket_form.html"
    success_url = reverse_lazy("tickets:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def dispatch(self, request, *args, **kwargs):
        ticket = self.get_object()

        if (
            request.user.role == User.Role.CUSTOMER
            and ticket.status == Ticket.Status.CLOSED
        ):
            raise PermissionDenied("Ticket đã đóng, không thể chỉnh sửa.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "Cập nhật ticket thành công!")
        response = super().form_valid(form)
        queue_ticket_change_email(
            self.object.pk,
            self.request.user.pk,
            "thông tin ticket được cập nhật",
        )
        return response


# 5. DELETE
class TicketDeleteView(RoleRequiredMixin, TicketQuerysetMixin, DeleteView):
    model = Ticket
    allowed_roles = [User.Role.MANAGER]
    template_name = "tickets/ticket_confirm_delete.html"
    success_url = reverse_lazy("tickets:list")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Đã xóa ticket thành công!")
        return super().delete(request, *args, **kwargs)


class TicketCommentView(LoginRequiredMixin, TicketQuerysetMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(self.get_queryset(), pk=pk)
        if ticket.status == Ticket.Status.CLOSED:
            messages.error(request, "Không thể bình luận trên ticket đã đóng.")
            return redirect("tickets:detail", pk=ticket.pk)
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.ticket = ticket
            comment.author = request.user
            comment.save()
            queue_ticket_change_email(ticket.pk, request.user.pk, "có bình luận mới")
            messages.success(request, "Đã thêm bình luận.")
            if request.headers.get("HX-Request") == "true":
                response = HttpResponse()
                response["HX-Redirect"] = reverse_lazy(
                    "tickets:detail", kwargs={"pk": ticket.pk}
                )
                return response
        else:
            for error in form.errors.values():
                messages.error(request, error)
        return redirect("tickets:detail", pk=ticket.pk)


class TicketAttachmentView(LoginRequiredMixin, TicketQuerysetMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(self.get_queryset(), pk=pk)
        if ticket.status == Ticket.Status.CLOSED:
            messages.error(request, "Ticket đã đóng, không thể đính kèm tệp.")
            return redirect("tickets:detail", pk=ticket.pk)
        form = AttachmentForm(request.POST, request.FILES)
        if form.is_valid():
            attachment = form.save(commit=False)
            attachment.ticket = ticket
            attachment.save()
            messages.success(request, "Đã tải tệp đính kèm.")
            if request.headers.get("HX-Request") == "true":
                response = HttpResponse()
                response["HX-Redirect"] = reverse_lazy(
                    "tickets:detail", kwargs={"pk": ticket.pk}
                )
                return response
        else:
            for error in form.errors.values():
                messages.error(request, error)
        return redirect("tickets:detail", pk=ticket.pk)


class TicketAssignView(LoginRequiredMixin, TicketQuerysetMixin, View):
    def post(self, request, pk):
        if request.user.role != User.Role.MANAGER:
            raise PermissionDenied("Chỉ quản lý mới được gán ticket.")
        ticket = get_object_or_404(self.get_queryset(), pk=pk)
        if ticket.status == Ticket.Status.CLOSED:
            raise PermissionDenied("Không thể gán ticket đã đóng.")
        assignee_id = request.POST.get("assignee")
        assignee = get_object_or_404(
            User.objects.filter(role__in=[User.Role.AGENT, User.Role.MANAGER]),
            pk=assignee_id,
        )
        ticket.assignee = assignee
        ticket.status = Ticket.Status.IN_PROGRESS
        ticket.save(update_fields=["assignee", "status", "updated_at"])
        queue_ticket_change_email(ticket.pk, request.user.pk, "được giao xử lý")
        messages.success(request, f"Đã gán ticket cho {assignee.username}.")
        if request.headers.get("HX-Request") == "true":
            response = HttpResponse()
            response["HX-Redirect"] = reverse_lazy(
                "tickets:detail", kwargs={"pk": ticket.pk}
            )
            return response
        return redirect("tickets:detail", pk=ticket.pk)


class TicketResolveView(LoginRequiredMixin, TicketQuerysetMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(self.get_queryset(), pk=pk)
        if request.user.role not in [User.Role.AGENT, User.Role.MANAGER]:
            raise PermissionDenied(
                "Chỉ nhân viên hỗ trợ hoặc quản lý mới được chuyển sang Đã xử lý."
            )
        if ticket.status != Ticket.Status.IN_PROGRESS:
            raise PermissionDenied(
                "Chỉ ticket đang được xử lý mới có thể chuyển sang Đã xử lý."
            )
        if request.user.role == User.Role.AGENT and ticket.assignee_id != request.user.pk:
            raise PermissionDenied("Nhân viên chỉ được xử lý ticket được giao cho mình.")
        ticket.status = Ticket.Status.RESOLVED
        ticket.save(update_fields=["status", "updated_at"])
        queue_ticket_change_email(ticket.pk, request.user.pk, "đã được xử lý")
        messages.success(request, "Đã chuyển ticket sang trạng thái Đã xử lý.")
        if request.headers.get("HX-Request") == "true":
            response = HttpResponse()
            response["HX-Redirect"] = reverse_lazy(
                "tickets:detail", kwargs={"pk": ticket.pk}
            )
            return response
        return redirect("tickets:detail", pk=ticket.pk)


class TicketCloseView(LoginRequiredMixin, TicketQuerysetMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(self.get_queryset(), pk=pk)
        is_creator = ticket.created_by == request.user
        is_manager = request.user.role == User.Role.MANAGER
        if not (is_creator or is_manager):
            raise PermissionDenied(
                "Chỉ người tạo ticket hoặc quản lý mới được đóng ticket."
            )
        if ticket.status != Ticket.Status.RESOLVED:
            raise PermissionDenied(
                "Chỉ có thể đóng ticket khi ticket đã ở trạng thái Đã xử lý."
            )
        ticket.status = Ticket.Status.CLOSED
        ticket.save(update_fields=["status", "updated_at"])
        queue_ticket_change_email(ticket.pk, request.user.pk, "đã được đóng")
        messages.success(request, "Đã đóng ticket.")
        if request.headers.get("HX-Request") == "true":
            response = HttpResponse()
            response["HX-Redirect"] = reverse_lazy(
                "tickets:detail", kwargs={"pk": ticket.pk}
            )
            return response
        return redirect("tickets:detail", pk=ticket.pk)


class TicketDashboardView(RoleRequiredMixin, TicketQuerysetMixin, ListView):
    allowed_roles = [User.Role.MANAGER]
    template_name = "tickets/dashboard.html"
    context_object_name = "tickets"
    model = Ticket

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        summary = get_dashboard_summary()
        context["totals"] = summary["totals"]
        context["agent_counts"] = summary["assignees"]
        return context
