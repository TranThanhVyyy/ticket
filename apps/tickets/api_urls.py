from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.api_urls import urlpatterns as auth_urlpatterns

from .api.views import (
    AgentListView,
    CategoryListView,
    DashboardSummaryView,
    TicketExportCreateView,
    TicketExportDetailView,
    TicketExportDownloadView,
    TicketViewSet,
)

router = DefaultRouter()
router.register("tickets", TicketViewSet, basename="api-ticket")

urlpatterns = [
    path("auth/", include((auth_urlpatterns, "accounts_api"))),
    path("categories/", CategoryListView.as_view(), name="api-categories"),
    path("agents/", AgentListView.as_view(), name="api-agents"),
    path("dashboard/", DashboardSummaryView.as_view(), name="api-dashboard"),
    path(
        "exports/tickets/",
        TicketExportCreateView.as_view(),
        name="api-ticket-export-create",
    ),
    path(
        "exports/tickets/<uuid:pk>/",
        TicketExportDetailView.as_view(),
        name="api-ticket-export-detail",
    ),
    path(
        "exports/tickets/<uuid:pk>/download/",
        TicketExportDownloadView.as_view(),
        name="api-ticket-export-download",
    ),
    path("", include(router.urls)),
]
