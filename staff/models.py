from django.db import models


# Create your models here.


class Specialist(models.Model):
    #  to be extended
    user = models.OneToOneField("users.BaseUser", on_delete=models.CASCADE, verbose_name="Пользователь")
    position = models.TextField(verbose_name="Должность")

    class Meta:
        verbose_name = "Специалист"
        verbose_name_plural = "Специалисты"

    def __str__(self):
        return f"{self.user}. {self.position}"


class Supervisor(models.Model):
    user = models.OneToOneField("users.BaseUser", on_delete=models.CASCADE, verbose_name="Пользователь")
    position = models.TextField(verbose_name="Должность")

    class Meta:
        verbose_name = "Руководитель"
        verbose_name_plural = "Руководители"

    def __str__(self):
        return f"{self.user}. {self.position}"
