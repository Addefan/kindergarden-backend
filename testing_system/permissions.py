from typing import Union

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from rest_framework import permissions

from children.models import Child
from staff.models import Specialist
from users.enums import BaseUserRole
from users.models import BaseUser


class IsNotParentTestMixin(UserPassesTestMixin):
    def test_func(self):
        user: BaseUser = self.request.user
        return user.role != BaseUserRole.PARENT


class IsSpecialistTestMixin(UserPassesTestMixin):
    def test_func(self):
        user: BaseUser = self.request.user
        return user.role == BaseUserRole.SPECIALIST


class IsChildParentTestMixin(UserPassesTestMixin):
    def test_func(self):
        request = self.request
        user: BaseUser = request.user
        child_id: Union[str, int] = request.GET.get("child_id", -1)
        return user.is_child_parent(child_id)


class IsInSpecialistGroupPermission(permissions.BasePermission):
    @staticmethod
    def check_specialist_permission(request):
        user: BaseUser = request.user
        if user.role != BaseUserRole.SPECIALIST:
            return True

        specialist = Specialist.objects.get(user=user)
        child_id = request.GET.get("child", None)
        group_id = request.GET.get("group", -1)

        if child_id:
            child = Child.objects.get(id=child_id)
            return child.group.id in specialist.group_set.values_list("id", flat=True) if child else False

        return int(group_id) in specialist.group_set.values_list("id", flat=True)

    def has_permission(self, request, view):
        return self.check_specialist_permission(request)

    def has_object_permission(self, request, view, object):
        return self.check_specialist_permission(request)


def is_not_parent_test(user: Union[BaseUser, AnonymousUser]) -> bool:
    if getattr(user, "role", None) == BaseUserRole.PARENT:
        raise PermissionDenied()
    return True
