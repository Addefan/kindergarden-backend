from django.db import models


class BaseUserRole(models.TextChoices):
    SUPERUSER = 'superuser', 'Суперпользователь'
    ADMIN = 'admin', 'Администратор'
    SUPERVISOR = 'supervisor', 'Руководитель'
    PARENT = 'parent', 'Родитель'
    SPECIALIST = 'specialist', 'Специалист'


GROUPS_FORBIDDEN_ACTIONS = {
    "parent": ["add_test", "delete_test", "create_test", "change_test", "view_session"],
}
