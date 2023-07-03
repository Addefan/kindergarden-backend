import uuid

from django.db import models
from django.urls import reverse

from .enums import QuestionType
from .querysets import SessionQuerySet


class Test(models.Model):
    hash = models.UUIDField(default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=500, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    slug = models.SlugField(max_length=500, verbose_name="Системное название (латиница)", null=True, blank=True)
    author = models.ForeignKey("users.BaseUser", on_delete=models.CASCADE, verbose_name="Автор")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата изменения")

    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"
        ordering = ["name"]


class Question(models.Model):
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    order = models.IntegerField(verbose_name="Номер")
    name = models.TextField(verbose_name="Формулировка")
    type = models.CharField(choices=QuestionType.choices, max_length=15, default=QuestionType.SELECT,
                            verbose_name="Тип")

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"


class Variant(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    text = models.TextField(verbose_name="Текст")
    score = models.FloatField(verbose_name="Балл")
    ind_edu_program_text = models.TextField(verbose_name="Текст для адаптивной образовательной программы")

    class Meta:
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответов"


class Session(models.Model):
    objects = SessionQuerySet.as_manager()

    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    started_at = models.DateTimeField(verbose_name="Дата прохождения теста")
    ended_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата окончания прохождения теста")
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    interpretation_text = models.TextField(verbose_name="Текст заключения")
    ind_edu_program_text = models.TextField(verbose_name="Текст для адаптивной образовательной программы")
    score_count = models.IntegerField(verbose_name="Количество баллов")

    def get_absolute_url(self):
        return reverse("session_detail", kwargs={"test_id": self.test_id, "id": self.id}),

    class Meta:
        verbose_name = "Сессия"
        verbose_name_plural = "Сессии"


class Answer(models.Model):
    session = models.ForeignKey("Session", on_delete=models.CASCADE, verbose_name="Сессия")
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    variant = models.ForeignKey("Variant", on_delete=models.CASCADE, verbose_name="Вариант")
    variant_text = models.TextField(verbose_name="Текст варианта ответа")
    ind_edu_program_text = models.TextField(verbose_name="Текст для адаптивной образовательной программы")

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"


class InterpretationRanges(models.Model):
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    interpretation_text = models.TextField(verbose_name="Текст заключения")
    score_from = models.FloatField()
    score_to = models.FloatField()

    class Meta:
        verbose_name = "Диапазон заключения"
        verbose_name_plural = "Диапазоны заключения"
