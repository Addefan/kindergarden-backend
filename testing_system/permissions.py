from django.contrib.auth.mixins import UserPassesTestMixin

from users.enums import BaseUserRole


class IsNotParentTestMixin(UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        return user.is_authenticated and user.role != BaseUserRole.PARENT
