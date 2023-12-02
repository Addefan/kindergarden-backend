from django.db import models


class AppointmentType(models.TextChoices):
    consultation = "consultation", "Консультация"
    diagnostic = "diagnostic", "Первичная диагностика"


class DiagnosisType(models.TextChoices):
    aut_spec_dis = "aut_spec_dis", "Расстройство аутического характера"
    other = "other", "Другой диагноз"
