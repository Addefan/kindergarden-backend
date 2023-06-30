from django.db import models


class BaseUserRole(models.TextChoices):
    SUPERUSER = 'superuser', 'Суперпользователь'
    ADMIN = 'admin', 'Администратор'
    SUPERVISOR = 'supervisor', 'Руководитель'
    PARENT = 'parent', 'Родитель'
    SPECIALIST = 'specialist', 'Специалист'
