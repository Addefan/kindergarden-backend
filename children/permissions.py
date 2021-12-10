from rest_framework import permissions


class ChildPermissions(permissions.BasePermission):
    authorized_actions = ('list', 'create', 'retrieve')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
        ))

    @classmethod
    def _is_authenticated(cls, request) -> bool:
        return request.user and request.user.is_authenticated

    @classmethod
    def _is_admin(cls, request):
        return cls._is_authenticated(request) and request.user.is_staff

    @classmethod
    def _is_superuser(cls, request) -> bool:
        return cls._is_authenticated(request) and request.user.is_superuser