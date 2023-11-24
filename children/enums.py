from django.db import models


class ApplicationStatus(models.TextChoices):
    APPROVED = "approved", "Принят"
    DECLINED = "declined", "Отказ"
    ON_APPROVAL = "on_approval", "На рассмотрении"
