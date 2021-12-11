from core.defaults import permissions

from users.models import BaseUser


class VBMAPPPermissions(permissions.NoPermissions):
    authorized_actions = ('retrieve', 'list')
    specialist_actions = ('create', 'partial_update', 'update', 'delete')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == BaseUser.BaseUserRole.SPECIALIST,
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == BaseUser.BaseUserRole.SPECIALIST,
        ))


