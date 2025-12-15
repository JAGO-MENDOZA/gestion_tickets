"""
Views for tickets app.
"""
from django.core.cache import cache
from django.db.models import Q
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework import filters, generics, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Comment, Ticket
from .permissions import IsAgent, IsTicketOwnerOrAgent
from .serializers import (
    CommentCreateSerializer,
    CommentSerializer,
    TicketCreateSerializer,
    TicketListSerializer,
    TicketSerializer,
    TicketUpdateSerializer,
)


class TicketViewSet(ModelViewSet):
    """
    ViewSet for Ticket model with optimized queries and caching.
    """

    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at", "priority", "status"]
    ordering = ["-created_at"]

    def get_queryset(self):
        """Get queryset with optimizations and filters."""
        queryset = Ticket.get_optimized_queryset()

        # Filter by user role
        if self.request.user.is_customer:
            queryset = queryset.filter(created_by=self.request.user)
        # Agents can see all tickets

        # Apply filters
        status_filter = self.request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        priority_filter = self.request.query_params.get("priority")
        if priority_filter:
            queryset = queryset.filter(priority=priority_filter)

        assigned_to_filter = self.request.query_params.get("assigned_to")
        if assigned_to_filter:
            queryset = queryset.filter(assigned_to_id=assigned_to_filter)

        return queryset

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == "list":
            return TicketListSerializer
        elif self.action == "create":
            return TicketCreateSerializer
        elif self.action in ["update", "partial_update"]:
            return TicketUpdateSerializer
        return TicketSerializer

    def get_permissions(self):
        """Return appropriate permissions based on action."""
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsTicketOwnerOrAgent()]
        elif self.action == "assign":
            return [IsAuthenticated(), IsAgent()]
        return [IsAuthenticated()]

    @method_decorator(ratelimit(key="user", rate="100/m", method="GET"))
    @method_decorator(ratelimit(key="ip", rate="200/m", method="GET"))
    def list(self, request, *args, **kwargs):
        """List tickets with caching."""
        cache_key = f"tickets_list_{request.user.id}_{request.query_params.urlencode()}"
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=300)  # 5 minutes
        return response

    @method_decorator(ratelimit(key="user", rate="50/m", method="GET"))
    def retrieve(self, request, *args, **kwargs):
        """Retrieve ticket with caching."""
        ticket_id = kwargs.get("pk")
        cache_key = f"ticket_detail_{ticket_id}"
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)

        response = super().retrieve(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=300)  # 5 minutes
        return response

    @method_decorator(ratelimit(key="user", rate="20/m", method="POST"))
    def create(self, request, *args, **kwargs):
        """Create ticket and send email notification."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()

        # Send email notification asynchronously
        from .tasks import send_ticket_created_email

        send_ticket_created_email.delay(ticket.id)

        # Send WebSocket notification
        from ticket_support.notifications.utils import send_ticket_notification

        send_ticket_notification("ticket_created", ticket.id, ticket.created_by.id)

        headers = self.get_success_headers(serializer.data)
        return Response(
            TicketSerializer(ticket, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    @method_decorator(ratelimit(key="user", rate="30/m", method="PUT"))
    @method_decorator(ratelimit(key="user", rate="30/m", method="PATCH"))
    def update(self, request, *args, **kwargs):
        """Update ticket and send email notification if status changed."""
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        old_status = instance.status

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()

        # Send email if status changed
        if old_status != ticket.status:
            from .tasks import send_ticket_status_changed_email

            send_ticket_status_changed_email.delay(ticket.id, old_status)

            # Send WebSocket notification
            from ticket_support.notifications.utils import send_ticket_notification

            send_ticket_notification("ticket_status_changed", ticket.id, ticket.created_by.id)

        return Response(TicketSerializer(ticket, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    @method_decorator(ratelimit(key="user", rate="10/m", method="POST"))
    def assign(self, request, pk=None):
        """Assign ticket to an agent."""
        ticket = self.get_object()
        agent_id = request.data.get("agent_id")

        if not agent_id:
            return Response(
                {"error": "agent_id is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        from django.contrib.auth import get_user_model

        User = get_user_model()
        try:
            agent = User.objects.get(id=agent_id, role="agent")
        except User.DoesNotExist:
            return Response(
                {"error": "Agent not found"}, status=status.HTTP_404_NOT_FOUND
            )

        ticket.assigned_to = agent
        ticket.save()

        return Response(TicketSerializer(ticket, context={"request": request}).data)


class CommentViewSet(ModelViewSet):
    """
    ViewSet for Comment model.
    """

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Get queryset with optimizations."""
        queryset = Comment.objects.select_related("created_by", "ticket").all()

        # Filter by ticket if provided
        ticket_id = self.request.query_params.get("ticket")
        if ticket_id:
            queryset = queryset.filter(ticket_id=ticket_id)

        # Filter by user role
        if self.request.user.is_customer:
            queryset = queryset.filter(ticket__created_by=self.request.user)

        return queryset

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == "create":
            return CommentCreateSerializer
        return CommentSerializer

    def get_permissions(self):
        """Return appropriate permissions based on action."""
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsTicketOwnerOrAgent()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        """Create comment and send notifications."""
        comment = serializer.save(created_by=self.request.user)

        # Send email notification asynchronously
        from .tasks import send_comment_added_email

        send_comment_added_email.delay(comment.id)

        # Send WebSocket notification
        from ticket_support.notifications.utils import send_comment_notification

        send_comment_notification(comment.id, comment.ticket.created_by.id)

    @method_decorator(ratelimit(key="user", rate="50/m", method="GET"))
    def list(self, request, *args, **kwargs):
        """List comments."""
        return super().list(request, *args, **kwargs)

    @method_decorator(ratelimit(key="user", rate="30/m", method="POST"))
    def create(self, request, *args, **kwargs):
        """Create comment."""
        return super().create(request, *args, **kwargs)

