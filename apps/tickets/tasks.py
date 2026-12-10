import logging
import smtplib
from datetime import timedelta
from pathlib import Path

from celery import Task, shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from openpyxl import Workbook

from apps.accounts.models import User

from .models import SlaNotification, Ticket, TicketExportJob

logger = logging.getLogger(__name__)


@shared_task(
    autoretry_for=(OSError, smtplib.SMTPException),
    retry_backoff=True,
    max_retries=3,
)
def send_ticket_change_email(
    ticket_id: str,
    actor_id: str,
    change: str,
) -> int:
    ticket = (
        Ticket.objects.select_related("created_by", "assignee")
        .filter(pk=ticket_id)
        .first()
    )
    if ticket is None:
        logger.warning(
            "ticket_notification_skipped",
            extra={"event": "ticket_notification_skipped", "ticket_id": ticket_id},
        )
        return 0

    recipients = {
        user.email.strip()
        for user in (ticket.created_by, ticket.assignee)
        if user and str(user.pk) != actor_id and user.email and user.email.strip()
    }
    if settings.TICKET_NOTIFICATION_EMAIL:
        recipients.add(settings.TICKET_NOTIFICATION_EMAIL)
    if not recipients:
        logger.info(
            "ticket_notification_skipped",
            extra={
                "event": "ticket_notification_skipped",
                "ticket_id": str(ticket.pk),
                "reason": "no_recipient_email_configured",
            },
        )
        return 0

    actor = User.objects.filter(pk=actor_id).only("username").first()
    actor_name = actor.username if actor else "Hệ thống"
    subject = f"[TicketDesk] Cập nhật ticket #{str(ticket.pk)[:8]}"
    message = (
        f"Ticket “{ticket.title}” đã được cập nhật.\n"
        f"Thay đổi: {change}\n"
        f"Người thực hiện: {actor_name}\n"
        f"Trạng thái hiện tại: {ticket.get_status_display()}."
    )
    sent = send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        sorted(recipients),
        fail_silently=False,
    )
    logger.info(
        "ticket_notification_sent",
        extra={
            "event": "ticket_notification_sent",
            "ticket_id": str(ticket.pk),
            "row_count": sent,
        },
    )
    return sent


def _excel_safe(value):
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return f"'{value}"
    return value


class TicketExportTask(Task):
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        if args:
            TicketExportJob.objects.filter(pk=args[0]).update(
                status=TicketExportJob.Status.FAILED,
                error_message="Không thể tạo tệp Excel. Vui lòng thử lại sau.",
                completed_at=timezone.now(),
            )
        logger.error(
            "ticket_export_failed",
            extra={
                "event": "ticket_export_failed",
                "export_job_id": str(args[0]) if args else "",
                "task_id": task_id,
            },
            exc_info=(type(exc), exc, exc.__traceback__),
        )
        super().on_failure(exc, task_id, args, kwargs, einfo)


@shared_task(bind=True, base=TicketExportTask)
def generate_ticket_export(self, job_id: str) -> str:
    job = TicketExportJob.objects.get(pk=job_id)
    job.status = TicketExportJob.Status.RUNNING
    job.started_at = timezone.now()
    job.error_message = ""
    job.save(update_fields=["status", "started_at", "error_message"])
    logger.info(
        "ticket_export_started",
        extra={"event": "ticket_export_started", "export_job_id": str(job.pk)},
    )

    workbook = Workbook(write_only=True)
    sheet = workbook.create_sheet("Tickets")
    sheet.append(
        [
            "Mã ticket",
            "Tiêu đề",
            "Mô tả",
            "Trạng thái",
            "Mức ưu tiên",
            "Danh mục",
            "Người tạo",
            "Người phụ trách",
            "Ngày tạo",
            "Cập nhật lần cuối",
        ]
    )
    tickets = Ticket.objects.select_related(
        "category", "created_by", "assignee"
    ).order_by("created_at")
    row_count = 0
    for ticket in tickets.iterator(chunk_size=1000):
        sheet.append(
            [
                str(ticket.pk),
                _excel_safe(ticket.title),
                _excel_safe(ticket.description),
                ticket.get_status_display(),
                ticket.get_priority_display(),
                ticket.category.name if ticket.category else "",
                ticket.created_by.username,
                ticket.assignee.username if ticket.assignee else "",
                ticket.created_at.isoformat(),
                ticket.updated_at.isoformat(),
            ]
        )
        row_count += 1

    export_root = Path(settings.PRIVATE_EXPORT_ROOT)
    export_root.mkdir(parents=True, exist_ok=True)
    file_name = f"ticket-export-{job.pk}.xlsx"
    workbook.save(export_root / file_name)

    job.file_name = file_name
    job.status = TicketExportJob.Status.COMPLETED
    job.completed_at = timezone.now()
    job.save(update_fields=["file_name", "status", "completed_at"])
    logger.info(
        "ticket_export_completed",
        extra={
            "event": "ticket_export_completed",
            "export_job_id": str(job.pk),
            "row_count": row_count,
        },
    )
    return file_name


@shared_task
def cleanup_expired_ticket_exports() -> int:
    cutoff = timezone.now() - timedelta(days=settings.TICKET_EXPORT_RETENTION_DAYS)
    expired_jobs = TicketExportJob.objects.filter(
        status__in=[TicketExportJob.Status.COMPLETED, TicketExportJob.Status.FAILED],
        created_at__lt=cutoff,
    )
    export_root = Path(settings.PRIVATE_EXPORT_ROOT).resolve()
    deleted = 0

    for job in expired_jobs.iterator():
        if job.file_name:
            file_name = Path(job.file_name)
            if file_name.name != job.file_name:
                raise ValueError("Unexpected export file name in database.")
            export_path = (export_root / file_name).resolve()
            if export_path.parent != export_root:
                raise ValueError(
                    "Export path must stay inside the private export folder."
                )
            export_path.unlink(missing_ok=True)
        job.delete()
        deleted += 1

    logger.info(
        "ticket_exports_cleaned",
        extra={"event": "ticket_exports_cleaned", "row_count": deleted},
    )
    return deleted


@shared_task(
    autoretry_for=(OSError, smtplib.SMTPException),
    retry_backoff=True,
    max_retries=3,
)
def remind_overdue_tickets() -> int:
    cutoff = timezone.now() - timedelta(days=3)
    today = timezone.localdate()
    overdue = (
        Ticket.objects.filter(status=Ticket.Status.NEW, created_at__lt=cutoff)
        .exclude(sla_notifications__notified_for_date=today)
        .select_related("created_by", "assignee")
        .distinct()
    )
    recipients = list(
        User.objects.filter(role=User.Role.MANAGER)
        .exclude(email="")
        .values_list("email", flat=True)
    )
    if not recipients:
        logger.info(
            "sla_reminder_skipped",
            extra={"event": "sla_reminder_skipped", "reason": "no_manager_email"},
        )
        return 0

    sent_count = 0
    for ticket in overdue.iterator():
        if SlaNotification.objects.filter(
            ticket=ticket, notified_for_date=today
        ).exists():
            continue
        sent = send_mail(
            subject=f"[TicketDesk] Ticket quá hạn #{str(ticket.pk)[:8]}",
            message=(
                f"Ticket “{ticket.title}” đã ở trạng thái Mới quá 3 ngày "
                "chưa được xử lý."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipients,
            fail_silently=False,
        )
        if sent:
            SlaNotification.objects.get_or_create(
                ticket=ticket,
                notified_for_date=today,
                defaults={"recipient_count": len(recipients)},
            )
            sent_count += 1

    logger.info(
        "sla_reminder_completed",
        extra={"event": "sla_reminder_completed", "row_count": sent_count},
    )
    return sent_count
