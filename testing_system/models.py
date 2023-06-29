from django.db import models


class Test(models.Model):
    hash = models.UUIDField()
    name = models.CharField(max_length=500, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    slug = models.CharField(max_length=500, verbose_name="Системное название", null=True, blank=True)
    author = models.ForeignKey("users.BaseUser", on_delete=models.CASCADE, verbose_name="Автор")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"


class Question(models.Model):
    class QuestionType(models.TextChoices):
        SELECT = "select", "Select"
        MULTISELECT = "multiselect", "Multiselect"

    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    order = models.IntegerField(verbose_name="Номер")
    name = models.TextField(verbose_name="Формулировка")
    type = models.CharField(choices=QuestionType.choices, max_length=15, default='select', verbose_name="Тип")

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
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    interpretation_text = models.TextField(verbose_name="Текст заключения")
    ind_edu_program_text = models.TextField(verbose_name="Текст для адаптивной образовательной программы")
    score_count = models.IntegerField(verbose_name="Количество баллов")

    class Meta:
        verbose_name = "Сессия"
        verbose_name_plural = "Сессии"


class Answer(models.Model):
    session = models.ForeignKey("Session", on_delete=models.CASCADE, verbose_name="Сессия")
    test = models.ForeignKey("Test", on_delete=models.CASCADE, verbose_name="Тест")
    variant = models.ForeignKey("Variant", on_delete=models.CASCADE, verbose_name="Вариант")
    variant_text = models.TextField(verbose_name='Текст варианта ответа')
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
