from rest_framework import permissions


class ParentPermissions(permissions.BasePermission):
    authorized_action = ('create', 'retrieve', 'update', 'partial_update', 'delete', 'list')
    specialist_action = ('retrieve', 'list')
    self_actions = ('update', 'partial_update', 'retrieve', 'list')
    admin_actions = ('update', 'partial_update', 'delete', 'list', 'retrieve')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_action and self._is_authenticated(request),
            view.action in self.specialist_action and self._is_authenticated(request) and request.user.role == 'specialist',
            view.action in self.admin_actions and any((self._is_admin(request), self._is_superuser(request))),
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.self_actions and obj.user == request.user,
            view.action in self.specialist_action and self._is_authenticated(request) and request.user.role == 'specialist',
            view.action in self.admin_actions and any((self._is_admin(request), self._is_superuser(request))),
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


class ParentPassportPermissions(permissions.BasePermission):
    authorized_action = ('create', 'update', 'partial_update', 'retrieve')
    self_actions = ('update', 'partial_update', 'retrieve')
    admin_actions = ('update', 'partial_update', 'delete', 'list', 'retrieve')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_action and self._is_authenticated(request),
            view.action in self.admin_actions and any((self._is_admin(request), self._is_superuser(request))),
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.self_actions and obj.parent == request.user.parent,
            view.action in self.admin_actions and any((self._is_admin(request), self._is_superuser(request))),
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
