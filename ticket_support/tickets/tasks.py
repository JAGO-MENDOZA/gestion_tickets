"""
Celery tasks for tickets app.
"""
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from .models import Comment, EmailLog, Ticket


@shared_task
def send_ticket_created_email(ticket_id):
    """Send email when a ticket is created."""
    try:
        ticket = Ticket.objects.select_related("created_by").get(id=ticket_id)
    except Ticket.DoesNotExist:
        return

    subject = f"Ticket Created: {ticket.title}"
    context = {
        "ticket": ticket,
        "user": ticket.created_by,
    }
    html_message = render_to_string("tickets/emails/ticket_created.html", context)
    plain_message = f"Your ticket '{ticket.title}' has been created successfully."

    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[ticket.created_by.email],
            html_message=html_message,
            fail_silently=False,
        )

        # Log email
        EmailLog.objects.create(
            to_email=ticket.created_by.email,
            subject=subject,
            body=html_message,
            ticket=ticket,
            status="sent",
        )
    except Exception as e:
        # Log failed email
        EmailLog.objects.create(
            to_email=ticket.created_by.email,
            subject=subject,
            body=html_message,
            ticket=ticket,
            status="failed",
        )
        raise


@shared_task
def send_ticket_status_changed_email(ticket_id, old_status):
    """Send email when ticket status changes."""
    try:
        ticket = Ticket.objects.select_related("created_by").get(id=ticket_id)
    except Ticket.DoesNotExist:
        return

    subject = f"Ticket Status Updated: {ticket.title}"
    context = {
        "ticket": ticket,
        "user": ticket.created_by,
        "old_status": old_status,
        "new_status": ticket.status,
    }
    html_message = render_to_string("tickets/emails/ticket_status_changed.html", context)
    plain_message = (
        f"Your ticket '{ticket.title}' status has been changed from "
        f"{old_status} to {ticket.status}."
    )

    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[ticket.created_by.email],
            html_message=html_message,
            fail_silently=False,
        )

        # Log email
        EmailLog.objects.create(
            to_email=ticket.created_by.email,
            subject=subject,
            body=html_message,
            ticket=ticket,
            status="sent",
        )
    except Exception as e:
        # Log failed email
        EmailLog.objects.create(
            to_email=ticket.created_by.email,
            subject=subject,
            body=html_message,
            ticket=ticket,
            status="failed",
        )
        raise


@shared_task
def send_comment_added_email(comment_id):
    """Send email when a comment is added to a ticket."""
    try:
        comment = Comment.objects.select_related("ticket", "ticket__created_by", "created_by").get(
            id=comment_id
        )
    except Comment.DoesNotExist:
        return

    # Don't send email to the comment author
    if comment.created_by == comment.ticket.created_by:
        return

    subject = f"New Comment on Ticket: {comment.ticket.title}"
    context = {
        "ticket": comment.ticket,
        "comment": comment,
        "user": comment.ticket.created_by,
    }
    html_message = render_to_string("tickets/emails/comment_added.html", context)
    plain_message = (
        f"A new comment has been added to your ticket '{comment.ticket.title}' "
        f"by {comment.created_by.username}."
    )

    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[comment.ticket.created_by.email],
            html_message=html_message,
            fail_silently=False,
        )

        # Log email
        EmailLog.objects.create(
            to_email=comment.ticket.created_by.email,
            subject=subject,
            body=html_message,
            ticket=comment.ticket,
            status="sent",
        )
    except Exception as e:
        # Log failed email
        EmailLog.objects.create(
            to_email=comment.ticket.created_by.email,
            subject=subject,
            body=html_message,
            ticket=comment.ticket,
            status="failed",
        )
        raise

