"""
User models.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    CUSTOMER = "customer", "Customer"
    AGENT = "agent", "Agent"


class User(AbstractUser):
    """
    Custom user model with role support.
    """

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
        help_text="User role in the system",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.username

    @property
    def is_customer(self):
        return self.role == Role.CUSTOMER

    @property
    def is_agent(self):
        return self.role == Role.AGENT

    def save(self, *args, **kwargs):
        """Override save to set is_staff for agents."""
        # Agents deben tener is_staff=True para acceder al admin
        # Solo aplicar automáticamente si no es superusuario (los superusuarios pueden configurar manualmente)
        if not self.is_superuser:
            if self.role == Role.AGENT:
                self.is_staff = True
            # No forzar is_staff=False para customers, permitir configuración manual
        super().save(*args, **kwargs)

