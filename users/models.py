from typing import Union
from uuid import uuid4

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import QuerySet

from users.enums import BaseUserRole

# Create your models here.
from users.utils import get_tomorrow


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Поле email должно быть не пустым")
        if not password:
            raise ValueError("Поле password должно быть не пустым")
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.is_email_confirmed = False  # is_active property will be responding with True
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Поле email должно быть не пустым")
        if not password:
            raise ValueError("Поле password должно быть не пустым")

        user = self.model(email=self.normalize_email(email))
        user.set_password(password)
        user.role = "superuser"
        user.is_email_confirmed = True  # is_active property will be responding with True
        user.save(using=self._db)
        return user


class BaseUser(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="Эл. почта")
    username = models.CharField(max_length=150, null=True, blank=True, default=None, verbose_name="Имя пользователя")
    first_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Имя")
    last_name = models.CharField(max_length=255, null=False, blank=False, verbose_name="Фамилия")
    is_email_confirmed = models.BooleanField(default=False, verbose_name="Почта подтверждена")
    patronymic = models.CharField(max_length=255, null=True, blank=True, verbose_name="Отчество")
    role = models.CharField(choices=BaseUserRole.choices, max_length=15, default="parent", verbose_name="Роль")
    photo_url = models.URLField(null=True, blank=True, verbose_name="Фото")
    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    @property
    def is_staff(self):
        return self.role in [
            BaseUserRole.ADMIN,
            BaseUserRole.SUPERVISOR,
            BaseUserRole.SUPERUSER,
            BaseUserRole.SPECIALIST,
        ]

    @property
    def is_superuser(self):
        return self.role == BaseUserRole.SUPERUSER

    @property
    def is_active(self):
        return self.is_email_confirmed

    def __str__(self) -> str:
        return f"{self.credentials}, {self.get_role_display().lower()}"

    @property
    def credentials(self):
        return f"{self.last_name or ''} {self.first_name or ''} {self.patronymic or ''}".strip()

    def is_child_parent(self, child: Union[str, int]) -> bool:
        user_children: QuerySet = self.child_set.values_list("id", flat=True)
        is_parent: bool = int(child) in user_children
        return is_parent

    class Meta:
        verbose_name_plural = "Пользователи"
        verbose_name = "Пользователь"


class RegistrationCode(models.Model):
    code = models.CharField(unique=True, max_length=32, verbose_name="Код")
    used = models.BooleanField(default=False, verbose_name="Использован")

    class Meta:
        verbose_name = "Код регистрации"
        verbose_name_plural = "Коды регистрации"

    def __str__(self):
        return f"Код регистрации {self.code}"


class AccountConfirm(models.Model):
    user = models.ForeignKey("BaseUser", on_delete=models.CASCADE, verbose_name="Пользователь")
    expires = models.DateTimeField(default=get_tomorrow, verbose_name="Истекает")
    confirm_code = models.CharField(default=uuid4, max_length=50, verbose_name="Код подтверждения")

    def __str__(self):
        return f"Код подтверждения аккаунта для {self.user.credentials}. Истекает {self.expires}"
