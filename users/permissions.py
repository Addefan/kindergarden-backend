from django.views import View

from rest_framework.request import Request

from core.defaults import permissions


class UsersPermissions(permissions.NoPermissions):
    """
    Default User Permissions
    No need to auth for safe actions
    Unsafe actions are only available to admins
    """

    anonymous_actions = ('login', 'create', )
    authorized_actions = ('logout', 'retrieve', 'list')

    def has_permission(self, request, view) -> bool:
        return any((
            view.action in self.anonymous_actions,
            view.action in self.authorized_actions and self._is_authenticated(request),
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return view.action in self.authorized_actions


