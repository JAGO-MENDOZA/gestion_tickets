"""
URLs for tickets app.
"""
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework.routers import DefaultRouter

from .views import CommentViewSet, TicketViewSet

router = DefaultRouter()
router.register(r"", TicketViewSet, basename="ticket")

app_name = "tickets"

urlpatterns = [
    # Rutas de comentarios (antes del router para evitar conflictos)
    path("comments/", CommentViewSet.as_view({"get": "list", "post": "create"}), name="comment-list"),
    path("comments/<int:pk>/", CommentViewSet.as_view({
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy"
    }), name="comment-detail"),
    # Rutas de tickets (después de comentarios)
    path("", include(router.urls)),
]

