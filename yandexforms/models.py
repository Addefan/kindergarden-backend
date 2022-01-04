from django.db import models


# Create your models here.

class Form(models.Model):
    form_id = models.CharField(max_length=255, verbose_name='ID формы')
    title = models.TextField(verbose_name='Название')

    class Meta:
        verbose_name = "Форма"
        verbose_name_plural = "Формы"

    def __str__(self):
        return f"Форма [{self.title}]"


class Answer(models.Model):
    form = models.ForeignKey('Form', on_delete=models.CASCADE, verbose_name="Форма")
    question = models.TextField(verbose_name="Вопрос")
    answer = models.TextField(verbose_name="Ответ")

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"

    def __str__(self):
        return f"Ответ {self.question} {self.answer} [{self.form.form_id}]"
