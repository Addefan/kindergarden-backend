from django.db import models


class SignupType(models.TextChoices):
    consultation = "consultation", "Консультация"
    diagnostic = "diagnostic", "Первичная диагностика"
