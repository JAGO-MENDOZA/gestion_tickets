"""
Ticket models.
"""
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import models
from django.db.models import Count, Max, Q

User = get_user_model()


class TicketStatus(models.TextChoices):
    OPEN = "open", "Open"
    IN_PROGRESS = "in_progress", "In Progress"
    RESOLVED = "resolved", "Resolved"
    CLOSED = "closed", "Closed"


class TicketPriority(models.TextChoices):
    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"
    URGENT = "urgent", "Urgent"


class Ticket(models.Model):
    """
    Ticket model for support requests.
    """

    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.OPEN,
    )
    priority = models.CharField(
        max_length=20,
        choices=TicketPriority.choices,
        default=TicketPriority.MEDIUM,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_tickets",
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["priority"]),
            models.Index(fields=["created_by"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"

    def save(self, *args, **kwargs):
        """Override save to invalidate cache."""
        super().save(*args, **kwargs)
        # Invalidate cache for ticket lists
        cache.delete("tickets_list")
        cache.delete(f"ticket_detail_{self.id}")

    @classmethod
    def get_optimized_queryset(cls):
        """Get optimized queryset with annotations."""
        return cls.objects.select_related(
            "created_by", "assigned_to"
        ).prefetch_related("comments__created_by").annotate(
            comment_count=Count("comments"),
            last_comment_date=Max("comments__created_at"),
        )


class Comment(models.Model):
    """
    Comment model for ticket discussions.
    """

    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    content = models.TextField()
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["ticket"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"Comment on {self.ticket.title} by {self.created_by.username}"

    def save(self, *args, **kwargs):
        """Override save to invalidate cache and update ticket."""
        super().save(*args, **kwargs)
        # Invalidate cache
        cache.delete("tickets_list")
        cache.delete(f"ticket_detail_{self.ticket.id}")
        # Update ticket updated_at
        self.ticket.save(update_fields=["updated_at"])


class EmailLog(models.Model):
    """
    Model to track sent emails.
    """

    to_email = models.EmailField()
    subject = models.CharField(max_length=255)
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name="email_logs",
        null=True,
        blank=True,
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ("sent", "Sent"),
            ("failed", "Failed"),
        ],
        default="sent",
    )

    class Meta:
        ordering = ["-sent_at"]
        indexes = [
            models.Index(fields=["to_email"]),
            models.Index(fields=["sent_at"]),
        ]

    def __str__(self):
        return f"Email to {self.to_email} - {self.subject}"

