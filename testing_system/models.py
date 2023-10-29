import uuid

from django.contrib.postgres.aggregates import ArrayAgg
from django.db import models
from django.db.models import Prefetch, QuerySet, F, Subquery
from django.db.models.functions import JSONObject

from core.utils.db_utils import ConcatWS
from .enums import QuestionType
from .querysets import SessionQuerySet, QuestionQuerySet, AnswerQuerySet, InterpretationRangesQuerySet


class TestQuerySet(QuerySet):
    def get_test_with_full_info(self, variant_queryset, **kwargs):
        return (
            self.filter(**kwargs)
            .prefetch_related(Prefetch("questions", queryset=Question.objects.prefetch_related(variant_queryset).all()))
            .first()
        )

    def get_test_with_full_info_by_hash(self, test_hash: uuid.uuid4):
        return self.get_test_with_full_info(hash=test_hash, variant_queryset="variants")

    def get_test_with_full_info_by_id(self, test_id):
        return self.get_test_with_full_info(
            id=test_id, variant_queryset=Prefetch("variants", queryset=Variant.objects.order_by("order").all())
        )

    def get_test_with_sessions(self, child_id):
        return self.prefetch_related(
            Prefetch("sessions", queryset=Session.objects.filter(child_id=child_id).order_by("-ended_at"))
        )

    def fetch_sessions_conclusions(self):
        subquery: Subquery = Subquery(Session.objects.fetch_sessions_aggregated_by_time())
        return (
            self.filter(is_main=True, sessions__started_at__in=subquery)
            .annotate(
                full_name=ConcatWS(
                    "sessions__child__last_name", "sessions__child__first_name", "sessions__child__patronymic"
                )
            )
            .annotate(
                results=ArrayAgg(
                    JSONObject(score_count=F("sessions__score_count"), full_name=F("full_name")),
                )
            )
            .values("id", "name", "results")
        )


class Test(models.Model):
    objects = TestQuerySet.as_manager()

    hash = models.UUIDField(default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=500, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    slug = models.SlugField(max_length=500, verbose_name="Системное название (латиница)", null=True, blank=True)
    author = models.ForeignKey("users.BaseUser", on_delete=models.CASCADE, verbose_name="Автор")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата изменения")
    is_main = models.BooleanField(default=False, verbose_name="Основной тест")

    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"


class Question(models.Model):
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест", related_name="questions")
    objects = QuestionQuerySet.as_manager()

    order = models.IntegerField(verbose_name="Номер")
    name = models.TextField(verbose_name="Формулировка")
    type = models.CharField(
        choices=QuestionType.choices, max_length=15, default=QuestionType.SELECT, verbose_name="Тип"
    )
    is_required = models.BooleanField(verbose_name="Обязательный вопрос")

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ["order"]


class Variant(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос", related_name="variants")
    text = models.TextField(verbose_name="Текст")
    score = models.FloatField(verbose_name="Балл")
    ind_edu_program_text = models.TextField(
        verbose_name="Текст для адаптированной образовательной программы", null=True, blank=True
    )
    interpretation_text = models.TextField(verbose_name="Текст заключения", null=True, blank=True)
    order = models.IntegerField(verbose_name="Порядковый номер")

    def __str__(self):
        return self.text.capitalize()

    class Meta:
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответов"
        ordering = ["order"]


class Session(models.Model):
    objects = SessionQuerySet.as_manager()

    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест", related_name="sessions")
    started_at = models.DateTimeField(verbose_name="Дата прохождения теста")
    ended_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата окончания прохождения теста")
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    interpretation_text = models.TextField(verbose_name="Текст заключения")
    ind_edu_program_text = models.TextField(verbose_name="Текст для адаптированной образовательной программы")
    score_count = models.IntegerField(verbose_name="Количество баллов")

    class Meta:
        verbose_name = "Сессия"
        verbose_name_plural = "Сессии"


class Answer(models.Model):
    objects = AnswerQuerySet.as_manager()

    session = models.ForeignKey("Session", on_delete=models.CASCADE, verbose_name="Сессия")
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    variants = models.ManyToManyField("Variant", through="AnswerVariant")
    ind_edu_program_text = models.TextField(verbose_name="Текст для адаптированной образовательной программы")

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"


class AnswerVariant(models.Model):
    variant = models.ForeignKey("Variant", on_delete=models.CASCADE)
    answer = models.ForeignKey("Answer", on_delete=models.CASCADE)
    variant_text = models.TextField(verbose_name="Текст варианта ответа")


class InterpretationRanges(models.Model):
    objects = InterpretationRangesQuerySet.as_manager()

    test = models.ForeignKey(
        "Test", on_delete=models.CASCADE, verbose_name="Тест", related_name="interpretation_ranges"
    )
    interpretation_text = models.TextField(verbose_name="Текст заключения")
    score_from = models.FloatField()
    score_to = models.FloatField()

    class Meta:
        verbose_name = "Диапазон заключения"
        verbose_name_plural = "Диапазоны заключения"
