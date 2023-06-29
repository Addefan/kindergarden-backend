from django.db import models


class QuestionType(models.TextChoices):
    SELECT = "select", "Select"
    MULTISELECT = "multiselect", "Multiselect"
