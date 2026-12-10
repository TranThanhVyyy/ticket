from django.urls import path

from .api import (
    CsrfTokenView,
    CurrentUserView,
    SessionLoginView,
    SessionLogoutView,
)

app_name = "accounts_api"

urlpatterns = [
    path("csrf/", CsrfTokenView.as_view(), name="csrf"),
    path("login/", SessionLoginView.as_view(), name="login"),
    path("logout/", SessionLogoutView.as_view(), name="logout"),
    path("me/", CurrentUserView.as_view(), name="me"),
]
