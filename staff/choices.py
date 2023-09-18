from django.db import models


class CategoryChoices(models.TextChoices):
    high_category = "High category", "Высшая категория"
    first_category = "First category", "Первая категория"
    fitness_for_the_job = "Fitness for the job", "Соответствие занимаемой должности"
