from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import User
from apps.tickets.models import Category, Ticket


class Command(BaseCommand):
    help = "Create deterministic demo accounts, categories, and tickets for real local review."

    def add_arguments(self, parser):
        parser.add_argument("--password", default="Demo@12345")

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]
        accounts = {
            "manager": User.Role.MANAGER,
            "agent1": User.Role.AGENT,
            "customer1": User.Role.CUSTOMER,
        }
        users = {}
        for username, role in accounts.items():
            user, _ = User.objects.get_or_create(username=username, defaults={"role": role})
            user.role = role
            user.is_staff = role == User.Role.MANAGER
            user.set_password(password)
            user.save()
            users[username] = user

        categories = {}
        for name in ("Phần cứng", "Phần mềm", "Tài khoản"):
            categories[name], _ = Category.objects.get_or_create(name=name)

        samples = [
            ("Không truy cập được VPN", "Kết nối VPN văn phòng bị từ chối.", Ticket.Status.NEW, Ticket.Priority.HIGH, "Phần mềm", None),
            ("Cấp lại quyền thư mục dùng chung", "Cần quyền đọc thư mục dự án cho nhóm mới.", Ticket.Status.IN_PROGRESS, Ticket.Priority.MEDIUM, "Tài khoản", "agent1"),
            ("Màn hình phòng họp nhấp nháy", "Màn hình HDMI mất tín hiệu theo chu kỳ.", Ticket.Status.RESOLVED, Ticket.Priority.HIGH, "Phần cứng", "agent1"),
            ("Cài đặt bộ công cụ phát triển", "Cài Python và Docker cho máy mới.", Ticket.Status.CLOSED, Ticket.Priority.LOW, "Phần mềm", "agent1"),
        ]
        created = 0
        for title, description, status, priority, category, assignee in samples:
            _ticket, was_created = Ticket.objects.get_or_create(
                title=title,
                created_by=users["customer1"],
                defaults={
                    "description": description,
                    "status": status,
                    "priority": priority,
                    "category": categories[category],
                    "assignee": users.get(assignee) if assignee else None,
                },
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f"Demo data ready: {len(users)} users, {len(categories)} categories, {created} new tickets."))
