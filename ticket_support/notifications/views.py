"""
Views for notifications app.
"""
from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from ticket_support.tickets.models import EmailLog


def websocket_demo_view(request):
    """Vista para demostrar notificaciones WebSocket."""
    return render(request, "notifications/websocket_demo.html")


class EmailLogListView(generics.ListAPIView):
    """
    View to list email logs for the authenticated user.
    """

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Get email logs for user's tickets."""
        if self.request.user.is_agent:
            return EmailLog.objects.select_related("ticket").all()
        return EmailLog.objects.filter(
            ticket__created_by=self.request.user
        ).select_related("ticket")

    def get_serializer_class(self):
        """Return serializer class."""
        from rest_framework import serializers

        class EmailLogSerializer(serializers.ModelSerializer):
            ticket_title = serializers.CharField(source="ticket.title", read_only=True)

            class Meta:
                model = EmailLog
                fields = [
                    "id",
                    "to_email",
                    "subject",
                    "body",
                    "sent_at",
                    "ticket",
                    "ticket_title",
                    "status",
                ]
                read_only_fields = ["id", "sent_at"]

        return EmailLogSerializer

