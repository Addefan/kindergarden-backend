from rest_framework import permissions

from users.models import BaseUser


class NoPermissions(permissions.BasePermission):

    def has_permission(self, request, view) -> bool:
        return False

    def has_object_permission(self, request, view, obj) -> bool:
        return False

    @classmethod
    def _is_authenticated(cls, request) -> bool:
        return request.user and request.user.is_authenticated

    @classmethod
    def _is_admin(cls, request):
        return cls._is_authenticated(request) and request.user.is_staff

    @classmethod
    def _is_superuser(cls, request) -> bool:
        return cls._is_authenticated(request) and request.user.is_superuser


class IsSpecialist(NoPermissions):

    def has_permission(self, request, view) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.SPECIALIST

    def has_object_permission(self, request, view, obj) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.SPECIALIST


class IsParent(NoPermissions):

    def has_permission(self, request, view) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.PARENT

    def has_object_permission(self, request, view, obj) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.PARENT

class IsSupervisor(NoPermissions):

    def has_permission(self, request, view) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.SUPERVISOR

    def has_object_permission(self, request, view, obj) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.SUPERVISOR

class IsSuperuser(NoPermissions):

    def has_permission(self, request, view) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.SUPERUSER

    def has_object_permission(self, request, view, obj) -> bool:
        return self._is_authenticated(request) and request.user.role == BaseUser.BaseUserRole.SUPERUSER
