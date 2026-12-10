from django.core.cache import cache
from django.db.models import Count, Q

from .models import Ticket

DASHBOARD_CACHE_KEY = "ticketdesk:dashboard:summary:v1"
DASHBOARD_CACHE_TIMEOUT = 60


def _build_dashboard_summary() -> dict:
    totals = Ticket.objects.aggregate(
        total=Count("id"),
        new=Count("id", filter=Q(status=Ticket.Status.NEW)),
        in_progress=Count("id", filter=Q(status=Ticket.Status.IN_PROGRESS)),
        resolved=Count("id", filter=Q(status=Ticket.Status.RESOLVED)),
        closed=Count("id", filter=Q(status=Ticket.Status.CLOSED)),
    )
    assignees = (
        Ticket.objects.exclude(assignee=None)
        .values("assignee__username")
        .annotate(total=Count("id"))
        .order_by("-total")
    )
    return {
        "totals": totals,
        "assignees": [
            {"username": row["assignee__username"], "total": row["total"]}
            for row in assignees
        ],
    }


def get_dashboard_summary() -> dict:
    return cache.get_or_set(
        DASHBOARD_CACHE_KEY,
        _build_dashboard_summary,
        timeout=DASHBOARD_CACHE_TIMEOUT,
    )
