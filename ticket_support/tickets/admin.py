"""
Admin configuration for tickets app.
"""
from django.contrib import admin

from config.admin import admin_site
from ticket_support.users.models import Role
from .models import Comment, EmailLog, Ticket


@admin.register(Ticket, site=admin_site)
class TicketAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "priority", "created_by", "assigned_to", "created_at"]
    list_filter = ["status", "priority", "created_at"]
    search_fields = ["title", "description"]
    raw_id_fields = ["created_by", "assigned_to"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("title", "description")}),
        ("Estado", {"fields": ("status", "priority")}),
        ("Asignación", {"fields": ("created_by", "assigned_to")}),
        ("Fechas", {"fields": ("created_at", "updated_at")}),
    )

    def has_module_permission(self, request):
        """Permitir acceso a Agents, Customers y superusuarios."""
        if not request.user.is_authenticated:
            return False
        # Superusuarios y Agents siempre tienen acceso
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return True
        # Customers también tienen acceso pero solo verán sus propios tickets
        if request.user.role == Role.CUSTOMER:
            return True
        return False

    def has_view_permission(self, request, obj=None):
        """Permisos de visualización según el rol."""
        if not request.user.is_authenticated:
            return False
        # Superusuarios y Agents pueden ver todos los tickets
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return True
        # Customers solo pueden ver sus propios tickets
        if request.user.role == Role.CUSTOMER:
            if obj is None:
                return True  # Pueden ver la lista (filtrada)
            return obj.created_by == request.user
        return False

    def has_change_permission(self, request, obj=None):
        """Permisos de edición según el rol."""
        if not request.user.is_authenticated:
            return False
        # Superusuarios y Agents pueden editar todos los tickets
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return True
        # Customers solo pueden editar sus propios tickets
        if request.user.role == Role.CUSTOMER:
            if obj is None:
                return True  # Pueden editar en la lista (solo sus tickets)
            return obj.created_by == request.user
        return False

    def has_add_permission(self, request):
        """Todos los usuarios autenticados pueden crear tickets."""
        return request.user.is_authenticated

    def has_delete_permission(self, request, obj=None):
        """Solo superusuarios pueden eliminar tickets."""
        return request.user.is_superuser

    def get_queryset(self, request):
        """Filtrar tickets según el rol del usuario."""
        qs = super().get_queryset(request)
        # Superusuarios y Agents ven todos los tickets
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return qs
        # Customers solo ven sus propios tickets
        if request.user.role == Role.CUSTOMER:
            return qs.filter(created_by=request.user)
        return qs.none()
    
    def get_readonly_fields(self, request, obj=None):
        """Campos de solo lectura según el rol."""
        readonly = list(self.readonly_fields)
        # Customers no pueden cambiar el estado ni la asignación de sus tickets
        if request.user.role == Role.CUSTOMER and not request.user.is_superuser:
            if obj and obj.created_by != request.user:
                return readonly
            readonly.extend(["status", "assigned_to"])
        return readonly


@admin.register(Comment, site=admin_site)
class CommentAdmin(admin.ModelAdmin):
    list_display = ["ticket", "created_by", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["content"]
    raw_id_fields = ["ticket", "created_by"]
    readonly_fields = ["created_at", "updated_at"]

    def has_module_permission(self, request):
        """Permitir acceso a Agents, Customers y superusuarios."""
        if not request.user.is_authenticated:
            return False
        # Superusuarios y Agents siempre tienen acceso
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return True
        # Customers también tienen acceso pero solo verán comentarios de sus tickets
        if request.user.role == Role.CUSTOMER:
            return True
        return False

    def has_view_permission(self, request, obj=None):
        """Permisos de visualización según el rol."""
        if not request.user.is_authenticated:
            return False
        # Superusuarios y Agents pueden ver todos los comentarios
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return True
        # Customers solo pueden ver comentarios de sus propios tickets
        if request.user.role == Role.CUSTOMER:
            if obj is None:
                return True  # Pueden ver la lista (filtrada)
            return obj.ticket.created_by == request.user
        return False

    def has_change_permission(self, request, obj=None):
        """Permisos de edición según el rol."""
        if not request.user.is_authenticated:
            return False
        # Superusuarios y Agents pueden editar todos los comentarios
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return True
        # Customers solo pueden editar sus propios comentarios
        if request.user.role == Role.CUSTOMER:
            if obj is None:
                return True  # Pueden editar en la lista (solo sus comentarios)
            return obj.created_by == request.user
        return False

    def has_add_permission(self, request):
        """Todos los usuarios autenticados pueden crear comentarios."""
        return request.user.is_authenticated

    def has_delete_permission(self, request, obj=None):
        """Solo superusuarios pueden eliminar comentarios."""
        return request.user.is_superuser

    def get_queryset(self, request):
        """Filtrar comentarios según el rol del usuario."""
        qs = super().get_queryset(request)
        # Superusuarios y Agents ven todos los comentarios
        if request.user.is_superuser or request.user.role == Role.AGENT:
            return qs
        # Customers solo ven comentarios de sus propios tickets
        if request.user.role == Role.CUSTOMER:
            return qs.filter(ticket__created_by=request.user)
        return qs.none()


@admin.register(EmailLog, site=admin_site)
class EmailLogAdmin(admin.ModelAdmin):
    list_display = ["to_email", "subject", "ticket", "status", "sent_at"]
    list_filter = ["status", "sent_at"]
    search_fields = ["to_email", "subject"]
    readonly_fields = ["sent_at", "to_email", "subject", "body", "ticket", "status"]

    def has_module_permission(self, request):
        """Permitir acceso solo a Agents y superusuarios."""
        if not request.user.is_authenticated:
            return False
        return request.user.is_superuser or request.user.role == Role.AGENT

    def has_view_permission(self, request, obj=None):
        """Agents y superusuarios pueden ver logs de emails."""
        if not request.user.is_authenticated:
            return False
        return request.user.is_superuser or request.user.role == Role.AGENT

    def has_change_permission(self, request, obj=None):
        """Los logs de email son solo lectura."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Solo superusuarios pueden eliminar logs."""
        return request.user.is_superuser
