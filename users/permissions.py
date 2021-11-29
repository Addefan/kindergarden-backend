from django.views import View
from rest_framework import permissions
from rest_framework.request import Request


class UsersPermissions(permissions.BasePermission):
    """
    Default User Permissions
    No need to auth for safe actions
    Unsafe actions are only available to admins
    """

    anonymous_actions = ['login', 'create', 'retrieve', ]
    authorized_actions = ['logout', 'list']
    admin_actions = ['update', 'partial_update']

    def has_permission(self, request, view) -> bool:
        return any((
            self._is_superuser(request),
            view.action in self.anonymous_actions,
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.admin_actions and self._is_admin(request),
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return all((
            self._is_superuser(request) or self._is_authenticated(request),
            view.action in self.admin_actions,
            obj.id == request.user.id,
        ))

    @classmethod
    def _is_authenticated(cls, request) -> bool:
        return request.user and request.user.is_authenticated

    @classmethod
    def _is_admin(cls, request):
        return cls._is_authenticated(request) and request.user.role == 'admin'

    @classmethod
    def _is_superuser(cls, request) -> bool:
        return cls._is_authenticated(request) and request.user.is_superuser
