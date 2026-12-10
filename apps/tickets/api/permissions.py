from rest_framework.permissions import BasePermission

from apps.accounts.models import User


class IsManager(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == User.Role.MANAGER
        )


class IsAgentOrManager(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role
            in [User.Role.AGENT, User.Role.MANAGER]
        )
