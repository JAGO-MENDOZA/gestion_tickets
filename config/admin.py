"""
Custom admin site configuration.
"""
from django.contrib import admin
from django.contrib.admin import AdminSite


class TicketSupportAdminSite(AdminSite):
    """Admin site personalizado para el sistema de tickets."""

    site_header = "Administración de Tickets"
    site_title = "Ticket Support Admin"
    index_title = "Panel de Administración"

    def has_permission(self, request):
        """
        Permite acceso al admin a:
        - Superusuarios
        - Usuarios con is_staff=True (Agents automáticamente tienen is_staff=True)
        """
        return request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser)


# Usar el admin site personalizado
admin_site = TicketSupportAdminSite(name="admin")

