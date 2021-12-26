from uuid import uuid4

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
from users.utils import get_tomorrow


class UserManager(BaseUserManager):
    def create_superuser(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("User must have an email")
        if not password:
            raise ValueError("User must have a password")

        user = self.model(
            email=self.normalize_email(email)
        )
        user.set_password(password)
        user.role = 'superuser'
        user.save(using=self._db)
        return user


class BaseUser(AbstractUser):
    roles = [
        ('superuser', 'Суперпольhttps://translate.google.com/translate?hl=ru&sl=en&u=https://stackoverflow.com/questions/49474632/typeerror-create-superuser-missing-1-required-positional-argument-profile-p&prev=search&pto=aueзователь'),
        ('admin', 'Администратор'),
        ('supervisor', 'Руководитель'),
        ('parent', 'Родитель'),
        ('specialist', 'Специалист'),
    ]

    class BaseUserRole(models.TextChoices):
        SUPERUSER = 'superuser', 'Суперпользователь'
        ADMIN = 'admin', 'Администратор'
        SUPERVISOR = 'supervisor', 'Руководитель'
        PARENT = 'parent', 'Родитель'
        SPECIALIST = 'specialist', 'Специалист'

    email = models.EmailField(unique=True, verbose_name="E-mail")
    username = models.CharField(max_length=150, null=True, blank=True, default=None)
    first_name = models.CharField(max_length=255, null=False, blank=False)
    last_name = models.CharField(max_length=255, null=False, blank=False)
    is_email_confirmed = models.BooleanField(default=False)
    patronymic = models.CharField(max_length=255, null=True, blank=True)  # if has no patronymic
    role = models.CharField(choices=roles, max_length=15, default="parent")
    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    @property
    def is_staff(self):
        return self.role in [self.BaseUserRole.ADMIN, self.BaseUserRole.SUPERVISOR, self.BaseUserRole.SUPERUSER]

    @property
    def is_superuser(self):
        return self.role == self.BaseUserRole.SUPERUSER

    def __str__(self) -> str:
        return f"{self.last_name} {self.first_name} {self.patronymic}"


class RegistrationCode(models.Model):
    code = models.CharField(unique=True, max_length=32)
    used = models.BooleanField(default=False)


class AccountConfirm(models.Model):
    user = models.ForeignKey('BaseUser', on_delete=models.CASCADE)
    expires = models.DateTimeField(default=get_tomorrow)
    confirm_code = models.CharField(default=uuid4, max_length=50)
