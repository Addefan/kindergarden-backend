from core.defaults import permissions
from users.models import BaseUser


class ChildPermissions(permissions.NoPermissions):
    authorized_actions = ('list', 'create', 'retrieve')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
        ))


class ChildInfoPermissions(permissions.NoPermissions):
    authorized_actions = ('create', 'retrieve')
    self_actions = ('update', 'partial_update', 'delete')

    def has_permission(self, request, view) -> bool:
        return any((
            self._is_authenticated(request),
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.self_actions and obj.child.user == request.user
        ))


class ApplicationPermissions(permissions.NoPermissions):
    authorized_actions = ('create', 'retrieve',)
    self_actions = ('update', 'partial_update', 'delete',)

    def has_permission(self, request, view) -> bool:
        return any((
            self._is_authenticated(request),
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.self_actions and obj.child.user == request.user
        ))
