"""
Custom permissions for tickets app.
"""
from rest_framework import permissions


class IsCustomerOrAgent(permissions.BasePermission):
    """
    Permission to check if user is customer or agent.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class IsTicketOwnerOrAgent(permissions.BasePermission):
    """
    Permission to check if user is ticket owner or agent.
    """

    def has_object_permission(self, request, view, obj):
        if request.user.is_agent:
            return True
        return obj.created_by == request.user


class IsAgent(permissions.BasePermission):
    """
    Permission to check if user is agent.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_agent

