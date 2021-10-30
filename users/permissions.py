from django.views import View
from rest_framework import permissions
from rest_framework.request import Request


class UsersPermissions(permissions.BasePermission):
    """
    Default User Permissions
    No need to auth for safe actions
    Unsafe actions are only available to admins
    """

    anonymous_actions = ['login', 'create', 'retrieve',]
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


class UsersRolePermissions(permissions.BasePermission):
    """
    User role delegation permissions
    Role updating rules are defined below:
     - If you are superuser you are allowed to change role of anyone
     - If you are admin you are allowed to change roles of non-admin users
     - If you are not admin you are not allowed to change anything
     - If you are admin you are allowed to change your role.
    Warning! Changing your own role to non-admin will prohibit role changing afterwards if you are not superuser
    """

    def has_permission(self, request: Request, view) -> bool:
        return all((
            self._is_authenticated(request),
            self._is_admin(request)
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            self._is_superuser,
            obj.id == request.user.id and obj.role == 'admin',
            request.user.role == 'admin' and obj.role != 'admin'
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
