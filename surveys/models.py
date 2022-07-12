import re

from django.conf import settings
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

    @property
    def hash(self):
        return re.search(settings.HASH_REGEX, self.url).group(0)

    def __str__(self):
        return f'{self.title} ({("..." if len(self.url) > 48 else "") + self.url[-48:]}) [{self.id}]'

    class Meta:
        verbose_name = 'Опрос'
        verbose_name_plural = 'Опросы'


class SurveyResult(models.Model):
    user = models.ForeignKey("users.BaseUser", on_delete=models.CASCADE, verbose_name="Пользователь")
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE, verbose_name="Ребенок", null=True)
    interpretation_results = models.TextField(null=True)
    created_at = models.DateTimeField()
    session_id = models.IntegerField(unique=True)
    survey = models.ForeignKey("Survey", on_delete=models.CASCADE, verbose_name="Опрос", related_name='survey_results')

    # def __str__(self):
    #     return f'{self.title} ({("..." if len(self.url) > 48 else "") + self.url[-48:]}) [{self.id}]'

    class Meta:
        verbose_name = 'Результат опроса'
        verbose_name_plural = 'Результаты опросов'


class UserAnswer(models.Model):
    user_answer = models.TextField()
    is_correct = models.BooleanField()
    question = models.CharField(max_length=300)
    question_id = models.IntegerField()
    type = models.CharField(max_length=50)

    survey_result = models.ForeignKey("SurveyResult", on_delete=models.CASCADE, related_name='user_answers')

    # def __str__(self) -> str:
    #     return f'[{self.user.__str__()}] [{self.answer.__str__()}] [{self.is_correct}]'
