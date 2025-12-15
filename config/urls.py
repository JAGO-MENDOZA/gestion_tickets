"""
URL configuration for ticket_support project.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from config.admin import admin_site

schema_view = get_schema_view(
    openapi.Info(
        title="Ticket Support API",
        default_version="v1",
        description="Sistema de gestión de tickets de soporte con notificaciones en tiempo real",
        contact=openapi.Contact(email="support@ticketsupport.com"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path("admin/", admin_site.urls),
    path("api/v1/auth/", include("ticket_support.users.urls")),
    path("api/v1/tickets/", include("ticket_support.tickets.urls")),
    path("api/v1/notifications/", include("ticket_support.notifications.urls")),
    path(
        "swagger/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
    path(
        "swagger.json",
        schema_view.without_ui(cache_timeout=0),
        name="schema-json",
    ),
]

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

