from django.contrib.auth.models import AbstractUser
from django.db import models


# Create your models here.


class BaseUser(AbstractUser):
    roles = [
        ('admin', 'Администратор'),
        ('supervisor', 'Руководитель'),
        ('parent', 'Родитель'),
        ('specialist', 'Специалист'),
    ]

    email = models.EmailField(unique=True, verbose_name="E-mail")
    username = models.CharField(max_length=150, null=True, blank=True, default=None)
    patronymic = models.CharField(max_length=255, null=True, blank=True)  # if has no patronymic
    role = models.CharField(choices=roles, max_length=15, default='parent')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self) -> str:
        return f"{self.last_name} {self.first_name} {self.patronymic}"
