from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from .views import react_app

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.tickets.api_urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("legacy/accounts/", include("apps.accounts.urls")),
    path("legacy/tickets/", include("apps.tickets.urls")),
    re_path(r"^(?!admin/|api/|legacy/|static/|media/).*$", react_app),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
