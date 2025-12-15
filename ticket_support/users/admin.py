"""
Admin configuration for users app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from config.admin import admin_site
from .models import Role, User


@admin.register(User, site=admin_site)
class UserAdmin(BaseUserAdmin):
    list_display = ["username", "email", "role", "is_staff", "created_at"]
    list_filter = ["role", "is_staff", "is_superuser", "is_active"]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Role", {"fields": ("role",)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Role", {"fields": ("role",)}),
    )

    def has_module_permission(self, request):
        """Permitir acceso al módulo de usuarios a Agents y superusuarios."""
        return request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser)

    def has_view_permission(self, request, obj=None):
        """Permitir ver usuarios a Agents y superusuarios."""
        return request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser)

    def has_change_permission(self, request, obj=None):
        """Permitir editar usuarios solo a superusuarios."""
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        """Permitir eliminar usuarios solo a superusuarios."""
        return request.user.is_superuser

    def has_add_permission(self, request):
        """Permitir agregar usuarios solo a superusuarios."""
        return request.user.is_superuser
    
    def get_readonly_fields(self, request, obj=None):
        """Campos de solo lectura para agents."""
        if request.user.is_superuser:
            return []
        # Agents pueden ver pero no editar usuarios
        return ["username", "email", "role", "is_staff", "is_superuser", "is_active", 
                "date_joined", "last_login", "first_name", "last_name", "groups", "user_permissions"]
