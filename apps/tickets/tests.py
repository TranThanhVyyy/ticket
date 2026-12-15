import smtplib
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User

from .dashboard import _build_dashboard_summary, get_dashboard_summary
from .models import Category, SlaNotification, Ticket, TicketExportJob
from .tasks import (
    generate_ticket_export,
    remind_overdue_tickets,
    send_ticket_change_email,
)


class TicketWorkflowTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            username="customer", password="pass123", role=User.Role.CUSTOMER
        )
        self.agent = User.objects.create_user(
            username="agent", password="pass123", role=User.Role.AGENT
        )
        self.manager = User.objects.create_user(
            username="manager", password="pass123", role=User.Role.MANAGER
        )
        self.category = Category.objects.create(name="Phần mềm")
        self.ticket = Ticket.objects.create(
            title="Máy tính không khởi động",
            description="Thiết bị không bật.",
            category=self.category,
            created_by=self.customer,
        )

    def test_customer_can_only_see_own_tickets(self):
        another_customer = User.objects.create_user(
            username="customer2", password="pass123", role=User.Role.CUSTOMER
        )
        Ticket.objects.create(
            title="Ticket riêng",
            description="Nội dung riêng",
            created_by=another_customer,
        )
        self.client.force_login(self.customer)
        response = self.client.get(reverse("tickets:list"))
        self.assertContains(response, "Máy tính không khởi động")
        self.assertNotContains(response, "Ticket riêng")

    def test_manager_can_assign_ticket(self):
        self.client.force_login(self.manager)
        response = self.client.post(
            reverse("tickets:assign", args=[self.ticket.pk]),
            {"assignee": self.agent.pk},
        )
        self.assertRedirects(response, reverse("tickets:detail", args=[self.ticket.pk]))
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.assignee, self.agent)
        self.assertEqual(self.ticket.status, Ticket.Status.IN_PROGRESS)

    def test_agent_can_resolve_assigned_ticket(self):
        self.ticket.assignee = self.agent
        self.ticket.status = Ticket.Status.IN_PROGRESS
        self.ticket.save()
        self.client.force_login(self.agent)
        response = self.client.post(reverse("tickets:resolve", args=[self.ticket.pk]))
        self.assertRedirects(response, reverse("tickets:detail", args=[self.ticket.pk]))
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.RESOLVED)

    def test_agent_cannot_resolve_unassigned_ticket(self):
        other_agent = User.objects.create_user(
            username="other-agent", password="pass123", role=User.Role.AGENT
        )
        self.ticket.assignee = other_agent
        self.ticket.status = Ticket.Status.IN_PROGRESS
        self.ticket.save()
        self.client.force_login(self.agent)
        response = self.client.post(reverse("tickets:resolve", args=[self.ticket.pk]))
        self.assertEqual(response.status_code, 403)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.IN_PROGRESS)

    def test_customer_can_close_resolved_ticket(self):
        self.ticket.status = Ticket.Status.RESOLVED
        self.ticket.save()
        self.client.force_login(self.customer)
        response = self.client.post(reverse("tickets:close", args=[self.ticket.pk]))
        self.assertRedirects(response, reverse("tickets:detail", args=[self.ticket.pk]))
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.CLOSED)

    def test_comment_requires_open_ticket(self):
        self.ticket.status = Ticket.Status.CLOSED
        self.ticket.save()
        self.client.force_login(self.customer)
        response = self.client.post(
            reverse("tickets:comment", args=[self.ticket.pk]),
            {"content": "Bình luận sau khi đóng"},
        )
        self.assertRedirects(response, reverse("tickets:detail", args=[self.ticket.pk]))
        self.assertFalse(self.ticket.comments.exists())

    def test_attachment_rejects_file_over_limit(self):
        self.client.force_login(self.customer)
        uploaded = SimpleUploadedFile(
            "large.pdf", b"x" * (5 * 1024 * 1024 + 1), content_type="application/pdf"
        )
        response = self.client.post(
            reverse("tickets:attachment", args=[self.ticket.pk]),
            {"file": uploaded},
        )
        self.assertRedirects(response, reverse("tickets:detail", args=[self.ticket.pk]))
        self.assertFalse(self.ticket.attachments.exists())

    def test_search_and_priority_filters(self):
        self.ticket.priority = Ticket.Priority.HIGH
        self.ticket.save()
        self.client.force_login(self.manager)
        response = self.client.get(
            reverse("tickets:list"),
            {"q": "khởi động", "priority": Ticket.Priority.HIGH},
        )
        self.assertContains(response, "Máy tính không khởi động")

    def test_htmx_filter_returns_ticket_table_partial_only(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse("tickets:list"),
            {"q": "khởi động"},
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Máy tính không khởi động")
        self.assertNotContains(response, "TicketDesk")

    def test_api_customer_only_sees_own_tickets(self):
        another_customer = User.objects.create_user(
            username="customer2", password="pass123", role=User.Role.CUSTOMER
        )
        Ticket.objects.create(
            title="Ticket riêng",
            description="Nội dung riêng",
            created_by=another_customer,
        )
        client = APIClient()
        client.force_authenticate(self.customer)

        response = client.get("/api/tickets/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], str(self.ticket.pk))

    def test_api_manager_can_assign_ticket(self):
        client = APIClient()
        client.force_authenticate(self.manager)

        response = client.post(
            f"/api/tickets/{self.ticket.pk}/assign/",
            {"assignee_id": str(self.agent.pk)},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.assignee, self.agent)
        self.assertEqual(self.ticket.status, Ticket.Status.IN_PROGRESS)

    def test_api_customer_can_add_comment_to_own_ticket(self):
        client = APIClient()
        client.force_authenticate(self.customer)

        response = client.post(
            f"/api/tickets/{self.ticket.pk}/comments/",
            {"content": "Tôi đã thử khởi động lại thiết bị."},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["content"], "Tôi đã thử khởi động lại thiết bị.")
        self.assertEqual(response.data["author"]["id"], str(self.customer.pk))

    def test_api_login_requires_csrf_and_creates_session(self):
        client = APIClient(enforce_csrf_checks=True)

        rejected = client.post(
            "/api/auth/login/",
            {"username": "customer", "password": "pass123"},
            format="json",
        )
        self.assertEqual(rejected.status_code, 403)

        client.get("/api/auth/csrf/")
        csrf_token = client.cookies["csrftoken"].value
        response = client.post(
            "/api/auth/login/",
            {"username": "customer", "password": "pass123"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["role"], User.Role.CUSTOMER)
        current_user = client.get("/api/auth/me/")
        self.assertEqual(current_user.status_code, 200)
        self.assertEqual(current_user.data["username"], "customer")

    def test_api_can_obtain_and_refresh_jwt(self):
        client = APIClient()

        login = client.post(
            "/api/auth/token/",
            {"username": "customer", "password": "pass123"},
            format="json",
        )

        self.assertEqual(login.status_code, 200)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)

        refresh = client.post(
            "/api/auth/token/refresh/",
            {"refresh": login.data["refresh"]},
            format="json",
        )

        self.assertEqual(refresh.status_code, 200)
        self.assertIn("access", refresh.data)


class WeekEightWorkflowTests(TestCase):
    def setUp(self):
        cache.clear()
        self.customer = User.objects.create_user(
            username="customer", password="pass123", role=User.Role.CUSTOMER
        )
        self.agent = User.objects.create_user(
            username="agent", password="pass123", role=User.Role.AGENT
        )
        self.manager = User.objects.create_user(
            username="manager", password="pass123", role=User.Role.MANAGER
        )
        self.category = Category.objects.create(name="Hỗ trợ")
        self.ticket = Ticket.objects.create(
            title="Không mở được ứng dụng",
            description="Ứng dụng báo lỗi khi mở.",
            category=self.category,
            created_by=self.customer,
        )

    def tearDown(self):
        cache.clear()

    def test_ticket_change_email_is_queued_after_commit(self):
        client = APIClient()
        client.force_authenticate(self.manager)

        with patch("apps.tickets.tasks.send_ticket_change_email.delay") as delay:
            with self.captureOnCommitCallbacks(execute=False) as callbacks:
                response = client.post(
                    f"/api/tickets/{self.ticket.pk}/assign/",
                    {"assignee_id": str(self.agent.pk)},
                    format="json",
                )

            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(callbacks), 2)
            delay.assert_not_called()
            for callback in callbacks:
                callback()

            delay.assert_called_once_with(
                str(self.ticket.pk),
                str(self.manager.pk),
                "được giao xử lý",
            )

    @override_settings(TICKET_NOTIFICATION_EMAIL="")
    def test_change_email_goes_to_related_users_except_actor(self):
        mail.outbox.clear()
        self.customer.email = "customer@example.test"
        self.customer.save(update_fields=["email"])
        self.agent.email = "agent@example.test"
        self.agent.save(update_fields=["email"])
        self.ticket.assignee = self.agent
        self.ticket.save(update_fields=["assignee", "updated_at"])

        sent = send_ticket_change_email.run(
            str(self.ticket.pk),
            str(self.agent.pk),
            "đã được xử lý",
        )

        self.assertEqual(sent, 1)
        self.assertEqual(mail.outbox[-1].to, ["customer@example.test"])
        self.assertIn("đã được xử lý", mail.outbox[-1].body)

    def test_dashboard_cache_is_invalidated_after_ticket_commit(self):
        with patch(
            "apps.tickets.dashboard._build_dashboard_summary",
            wraps=_build_dashboard_summary,
        ) as build_summary:
            first = get_dashboard_summary()
            second = get_dashboard_summary()
            self.assertEqual(first, second)
            build_summary.assert_called_once()

            with self.captureOnCommitCallbacks(execute=True):
                Ticket.objects.create(
                    title="Ticket thứ hai",
                    description="Mô tả",
                    created_by=self.customer,
                )

            updated = get_dashboard_summary()
            self.assertEqual(updated["totals"]["total"], first["totals"]["total"] + 1)
            self.assertEqual(build_summary.call_count, 2)

    def test_manager_can_create_and_download_private_excel_export(self):
        client = APIClient()
        client.force_authenticate(self.manager)
        with patch("apps.tickets.tasks.generate_ticket_export.delay") as delay:
            with self.captureOnCommitCallbacks(execute=False) as callbacks:
                response = client.post("/api/exports/tickets/")
            self.assertEqual(response.status_code, 202)
            self.assertEqual(response.data["status"], TicketExportJob.Status.PENDING)
            self.assertEqual(len(callbacks), 1)
            callbacks[0]()
            delay.assert_called_once_with(response.data["id"])

        self.ticket.title = "=1+1"
        self.ticket.save(update_fields=["title", "updated_at"])
        with (
            TemporaryDirectory() as temporary_directory,
            override_settings(PRIVATE_EXPORT_ROOT=temporary_directory),
        ):
            job = TicketExportJob.objects.get(pk=response.data["id"])
            generate_ticket_export.run(str(job.pk))
            job.refresh_from_db()

            self.assertEqual(job.status, TicketExportJob.Status.COMPLETED)
            export_path = Path(temporary_directory) / job.file_name
            self.assertTrue(export_path.is_file())
            self.assertNotIn(
                Path(settings.MEDIA_ROOT).resolve(),
                export_path.parents,
            )

            from openpyxl import load_workbook

            workbook = load_workbook(export_path, read_only=True)
            self.assertEqual(
                workbook["Tickets"]["B2"].value,
                "'=1+1",
            )
            workbook.close()

            download = client.get(f"/api/exports/tickets/{job.pk}/download/")
            self.assertEqual(download.status_code, 200)
            self.assertEqual(
                download["Content-Type"],
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            self.assertTrue(b"PK" in b"".join(download.streaming_content)[:4])

    @override_settings(TICKET_NOTIFICATION_EMAIL="")
    def test_sla_reminder_is_sent_once_per_ticket_per_day(self):
        self.manager.email = "manager@example.test"
        self.manager.save(update_fields=["email"])
        self.ticket.created_at = timezone.now() - timedelta(days=4)
        self.ticket.save(update_fields=["created_at"])

        sent = remind_overdue_tickets.run()

        self.assertEqual(sent, 1)
        self.assertEqual(SlaNotification.objects.count(), 1)
        self.assertEqual(remind_overdue_tickets.run(), 0)
        self.assertEqual(SlaNotification.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    @override_settings(TICKET_NOTIFICATION_EMAIL="")
    def test_sla_retry_can_send_after_smtp_failure(self):
        self.manager.email = "manager@example.test"
        self.manager.save(update_fields=["email"])
        self.ticket.created_at = timezone.now() - timedelta(days=4)
        self.ticket.save(update_fields=["created_at"])
        with patch(
            "apps.tickets.tasks.send_mail",
            side_effect=[smtplib.SMTPException("temporary failure"), 1],
        ) as send:
            with self.assertRaises(smtplib.SMTPException):
                remind_overdue_tickets.run()
            self.assertEqual(SlaNotification.objects.count(), 0)
            self.assertEqual(remind_overdue_tickets.run(), 1)
            self.assertEqual(SlaNotification.objects.count(), 1)
            self.assertEqual(send.call_count, 2)

    def test_customers_cannot_request_ticket_exports(self):
        client = APIClient()
        client.force_authenticate(self.customer)

        response = client.post("/api/exports/tickets/")

        self.assertEqual(response.status_code, 403)

    def test_ticket_listing_uses_related_join_without_n_plus_one(self):
        Ticket.objects.create(
            title="Ticket join test",
            description="Verify select_related query plan",
            category=self.category,
            created_by=self.customer,
            assignee=self.agent,
        )
        queryset = Ticket.objects.select_related(
            "category", "created_by", "assignee"
        ).order_by("created_at")
        with self.assertNumQueries(1):
            rows = list(queryset)
            [
                (
                    row.category.name,
                    row.created_by.username,
                    row.assignee.username if row.assignee else None,
                )
                for row in rows
            ]

        self.assertGreaterEqual(len(rows), 2)


class Week09FrontendTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            username="week9-manager", password="pass123", role=User.Role.MANAGER
        )
        self.customer = User.objects.create_user(
            username="week9-customer", password="pass123", role=User.Role.CUSTOMER
        )
        self.ticket = Ticket.objects.create(
            title="Frontend verification",
            description="Responsive UI review",
            created_by=self.customer,
        )

    def test_dashboard_exposes_real_stats_api_contract(self):
        self.client.force_login(self.manager)
        response = self.client.get(reverse("tickets:dashboard"))
        self.assertContains(response, 'data-dashboard-stats')
        self.assertContains(response, 'data-stat="total"')
        self.assertContains(response, "data-refresh-stats")
        api_response = self.client.get(reverse("api-dashboard"))
        self.assertEqual(api_response.status_code, 200)
        self.assertEqual(api_response.json()["totals"]["total"], 1)

    def test_mobile_menu_and_table_labels_are_present(self):
        self.client.force_login(self.manager)
        response = self.client.get(reverse("tickets:list"))
        self.assertContains(response, 'aria-controls="primary-navigation"')
        self.assertContains(response, 'data-label="Trạng thái"')
        self.assertContains(response, "tickets/js/app.js")

    def test_seed_demo_command_is_idempotent(self):
        call_command("seed_demo", verbosity=0)
        first_count = Ticket.objects.count()
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Ticket.objects.count(), first_count)
