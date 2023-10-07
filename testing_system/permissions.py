from typing import Union

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied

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


def is_not_parent_test(user: Union[BaseUser, AnonymousUser]) -> bool:
    if getattr(user, "role", None) == BaseUserRole.PARENT:
        raise PermissionDenied()
    return True
