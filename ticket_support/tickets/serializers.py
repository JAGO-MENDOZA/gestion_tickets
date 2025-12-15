"""
Serializers for tickets app.
"""
from rest_framework import serializers

from ticket_support.users.serializers import UserSerializer

from .models import Comment, Ticket


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model."""

    created_by = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "ticket", "content", "created_by", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class CommentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating comments."""

    class Meta:
        model = Comment
        fields = ["ticket", "content"]


class TicketSerializer(serializers.ModelSerializer):
    """Serializer for Ticket model with annotations."""

    created_by = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    comment_count = serializers.IntegerField(read_only=True)
    last_comment_date = serializers.DateTimeField(read_only=True, allow_null=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "created_by",
            "assigned_to",
            "created_at",
            "updated_at",
            "comment_count",
            "last_comment_date",
            "comments",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "created_by"]


class TicketListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for ticket lists."""

    created_by = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    comment_count = serializers.IntegerField(read_only=True)
    last_comment_date = serializers.DateTimeField(read_only=True, allow_null=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "created_by",
            "assigned_to",
            "created_at",
            "updated_at",
            "comment_count",
            "last_comment_date",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "created_by"]


class TicketCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating tickets."""

    class Meta:
        model = Ticket
        fields = ["title", "description", "priority"]

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class TicketUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating tickets."""

    class Meta:
        model = Ticket
        fields = ["title", "description", "status", "priority", "assigned_to"]

