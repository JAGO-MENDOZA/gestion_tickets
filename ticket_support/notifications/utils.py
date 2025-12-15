"""
Utility functions for notifications.
"""
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

channel_layer = get_channel_layer()


def send_ticket_notification(event_type, ticket_id, user_id, message=None):
    """
    Send ticket notification via WebSocket.
    
    Args:
        event_type: Type of event (e.g., 'ticket_created', 'ticket_status_changed')
        ticket_id: ID of the ticket
        user_id: ID of the user to notify
        message: Optional message
    """
    if not channel_layer:
        return

    if message is None:
        messages = {
            "ticket_created": "A new ticket has been created",
            "ticket_status_changed": "Ticket status has been updated",
        }
        message = messages.get(event_type, "Ticket updated")

    async_to_sync(channel_layer.group_send)(
        f"user_{user_id}",
        {
            "type": "ticket_notification",
            "event_type": event_type,
            "ticket_id": ticket_id,
            "message": message,
        },
    )


def send_comment_notification(comment_id, user_id, message=None):
    """
    Send comment notification via WebSocket.
    
    Args:
        comment_id: ID of the comment
        user_id: ID of the user to notify
        message: Optional message
    """
    if not channel_layer:
        return

    from ticket_support.tickets.models import Comment

    try:
        comment = Comment.objects.select_related("ticket").get(id=comment_id)
    except Comment.DoesNotExist:
        return

    if message is None:
        message = f"A new comment has been added to ticket '{comment.ticket.title}'"

    async_to_sync(channel_layer.group_send)(
        f"user_{user_id}",
        {
            "type": "comment_notification",
            "event_type": "comment_added",
            "ticket_id": comment.ticket.id,
            "comment_id": comment_id,
            "message": message,
        },
    )

