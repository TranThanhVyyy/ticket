from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.TicketListView.as_view(), name="list"),
    path("dashboard/", views.TicketDashboardView.as_view(), name="dashboard"),
    path("new/", views.TicketCreateView.as_view(), name="create"),
    path("<uuid:pk>/", views.TicketDetailView.as_view(), name="detail"),
    path("<uuid:pk>/edit/", views.TicketUpdateView.as_view(), name="update"),
    path("<uuid:pk>/delete/", views.TicketDeleteView.as_view(), name="delete"),
    path("<uuid:pk>/comment/", views.TicketCommentView.as_view(), name="comment"),
    path(
        "<uuid:pk>/attachment/", views.TicketAttachmentView.as_view(), name="attachment"
    ),
    path("<uuid:pk>/assign/", views.TicketAssignView.as_view(), name="assign"),
    path("<uuid:pk>/resolve/", views.TicketResolveView.as_view(), name="resolve"),
    path("<uuid:pk>/close/", views.TicketCloseView.as_view(), name="close"),
]
