import argparse
import os
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django

django.setup()

from django.db import connection, transaction

from apps.accounts.models import User
from apps.tickets.models import Category, Ticket


def benchmark(count: int) -> dict:
    with transaction.atomic():
        category, _ = Category.objects.get_or_create(name="Benchmark tổng hợp")
        customer = User.objects.create_user(
            username=f"benchmark-customer-{int(time.time())}",
            password="not-a-real-password",
            role=User.Role.CUSTOMER,
        )
        agent = User.objects.create_user(
            username=f"benchmark-agent-{int(time.time())}",
            password="not-a-real-password",
            role=User.Role.AGENT,
        )
        Ticket.objects.bulk_create(
            [
                Ticket(
                    title=f"Benchmark ticket {index}",
                    description="Synthetic benchmark record",
                    status=(
                        Ticket.Status.NEW
                        if index % 2
                        else Ticket.Status.IN_PROGRESS
                    ),
                    priority=Ticket.Priority.MEDIUM,
                    category=category,
                    created_by=customer,
                    assignee=agent if index % 3 == 0 else None,
                )
                for index in range(count)
            ],
            batch_size=1000,
        )

        before_query = Ticket.objects.filter(status=Ticket.Status.NEW)
        started = time.perf_counter()
        before_count = sum(
            1
            for ticket in before_query.only("id", "title", "status", "priority")
        )
        before_ms = (time.perf_counter() - started) * 1000

        optimized_query = (
            Ticket.objects.filter(status=Ticket.Status.NEW)
            .select_related("category", "created_by", "assignee")
            .order_by("-created_at")
        )
        started = time.perf_counter()
        optimized_count = optimized_query.count()
        warm_ms = (time.perf_counter() - started) * 1000

        optimized_query = optimized_query[:20]
        plan_sql, plan_params = optimized_query.query.sql_with_params()
        with connection.cursor() as cursor:
            cursor.execute(f"EXPLAIN ANALYZE {plan_sql}", plan_params)
            plan = "\n".join(row[0] for row in cursor.fetchall())

        transaction.set_rollback(True)

    return {
        "database": connection.vendor,
        "synthetic_ticket_count": count,
        "before_iteration_count": before_count,
        "optimized_count_query": optimized_count,
        "before_iteration_ms": round(before_ms, 3),
        "optimized_count_ms": round(warm_ms, 3),
        "explain_analyze": plan,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a synthetic PostgreSQL benchmark inside a rollback-only transaction."
    )
    parser.add_argument("--count", type=int, default=10000)
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be at least 1")
    print(benchmark(args.count))


if __name__ == "__main__":
    main()
