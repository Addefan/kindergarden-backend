from django.db import models


class AppointmentType(models.TextChoices):
    consultation = "consultation", "Консультация"
    diagnostic = "diagnostic", "Первичная диагностика"
