"""
WebSocket consumers for notifications.
"""
import json

from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model

User = get_user_model()


class TicketNotificationConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for ticket notifications.
    """

    async def connect(self):
        """Handle WebSocket connection."""
        self.user = self.scope["user"]
        if not self.user.is_authenticated:
            await self.close()
            return

        # Create user-specific group
        self.group_name = f"user_{self.user.id}"

        # Join group
        await self.channel_layer.group_add(self.group_name, self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        """Handle messages received from WebSocket."""
        try:
            data = json.loads(text_data)
            message_type = data.get("type")

            if message_type == "ping":
                await self.send(text_data=json.dumps({"type": "pong"}))
        except json.JSONDecodeError:
            pass

    async def ticket_notification(self, event):
        """Send ticket notification to WebSocket."""
        await self.send(
            text_data=json.dumps(
                {
                    "type": "ticket_notification",
                    "event": event["event_type"],
                    "ticket_id": event["ticket_id"],
                    "message": event["message"],
                }
            )
        )

    async def comment_notification(self, event):
        """Send comment notification to WebSocket."""
        await self.send(
            text_data=json.dumps(
                {
                    "type": "comment_notification",
                    "event": event["event_type"],
                    "ticket_id": event["ticket_id"],
                    "comment_id": event.get("comment_id"),
                    "message": event["message"],
                }
            )
        )

