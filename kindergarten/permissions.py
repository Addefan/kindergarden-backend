from rest_framework import permissions


class VBMAPPPermissions(permissions.BasePermission):
    authorized_actions = ('retrieve',)
    specialist_actions = ('partial_update', 'update')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(request) and request.user.role == 'specialist',
            self._is_admin(request) or self._is_superuser(request),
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
