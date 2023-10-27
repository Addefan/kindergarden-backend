from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


# Create your models here.


class Parent(models.Model):
    class Role(models.TextChoices):
        MOTHER = "мать", "Мать"
        FATHER = "отец", "Отец"

    user = models.ForeignKey(
        "users.BaseUser", null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Пользователь"
    )
    first_name = models.CharField(max_length=255, verbose_name="Имя", null=True, blank=True)
    last_name = models.CharField(max_length=255, verbose_name="Фамилия", null=True, blank=True)
    patronymic = models.CharField(max_length=255, null=True, blank=True, verbose_name="Отчество")
    role = models.CharField(null=True, blank=True, max_length=64, choices=Role.choices, verbose_name="Роль")
    work_company = models.TextField(null=True, blank=True, verbose_name="Место работы")
    work_position = models.CharField(null=True, blank=True, max_length=255, verbose_name="Должность")
    phone = PhoneNumberField(null=True, blank=True, verbose_name="Номер телефона")
    address_official = models.TextField(null=True, blank=True, verbose_name="Адрес места регистрации")
    address_real = models.TextField(null=True, blank=True, verbose_name="Адрес фактического места пребывания")
    is_confirmed = models.BooleanField(default=False, verbose_name="Подтвержденный аккаунт")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата изменения")

    class Meta:
        verbose_name = "Родитель"
        verbose_name_plural = "Родители"

    def __str__(self):
        return f"{self.credentials} [{self.get_role_display()}]"

    @property
    def credentials(self):
        return f"{self.last_name} {self.first_name} {self.patronymic if self.patronymic else ''}"


# Only RF Passport ???
class Passport(models.Model):
    parent = models.OneToOneField("Parent", on_delete=models.CASCADE, verbose_name="Родитель")
    series = models.CharField(max_length=4, verbose_name="Серия")
    number = models.CharField(max_length=6, verbose_name="Номер")
    received_at = models.DateField(verbose_name="Дата получения")
    emitter = models.TextField(verbose_name="Паспорт выдан")
    emitter_unit_code = models.CharField(max_length=7, verbose_name="Код подразделения")

    class Meta:
        verbose_name = "Паспорт"
        verbose_name_plural = "Паспорта"

    def __str__(self):
        return f"Паспорт [{self.parent}]"
