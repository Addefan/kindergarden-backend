from django.db import models


# Create your models here.


class Survey(models.Model):
    class Placement(models.TextChoices):
        PORTRAIT = 'portrait', 'Цифровой портрет ребенка'
        COMMON = 'common', 'Общий'

    title = models.CharField(max_length=255, verbose_name='Название')
    place = models.CharField(max_length=31, choices=Placement.choices, verbose_name='Расположение')
    url = models.URLField(verbose_name='Ссылка')
    is_active = models.BooleanField(default=False, verbose_name='Активный')

    def __str__(self):
        return f'{self.title} ({("..." if len(self.url) > 48 else "") + self.url[-48:]}) [{self.id}]'

    class Meta:
        verbose_name = 'Опрос'
        verbose_name_plural = 'Опросы'
