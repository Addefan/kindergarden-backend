import pytz
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from consultations.enums import AppointmentType, DiagnosisType
from staff.models import Specialist


class Appointment(models.Model):
    full_name = models.CharField(verbose_name="ФИО родителя", max_length=255)
    phone_number = PhoneNumberField(verbose_name="Номер телефона", region="RU")
    email = models.EmailField(verbose_name="Почта", max_length=255)
    child_age = models.IntegerField(
        verbose_name="Возраст ребенка", validators=(MinValueValidator(0), MaxValueValidator(8))
    )
    reason = models.TextField(verbose_name="Причина обращения", blank=True, null=True)
    specialist = models.ForeignKey(
        Specialist,
        verbose_name="Специалист",
        on_delete=models.CASCADE,
        related_name="consultations",
        null=True,
        blank=True,
    )
    type = models.CharField(
        verbose_name="Тип записи", choices=AppointmentType.choices, max_length=31, default=AppointmentType.consultation
    )
    start_time = models.DateTimeField(verbose_name="Время начала записи", blank=True, null=True)
    end_time = models.DateTimeField(verbose_name="Время конца записи", blank=True, null=True)
    diagnosis = models.CharField(
        verbose_name="Диагноз", max_length=15, choices=DiagnosisType.choices, blank=True, null=True
    )
    comment = models.TextField(verbose_name="Комментарий", blank=True, null=True)

    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError({"start_time": "'start_time' have to be less than 'end_time'"})

        return super(Appointment, self).clean()

    def __str__(self):
        appointment_time = (
            self.start_time.astimezone(pytz.timezone("Europe/Moscow")).strftime("%d.%m.%Y, %H:%M")
            if self.start_time
            else "[время не установлено]"
        )
        return f"""{self.get_type_display()} {appointment_time} [{self.specialist.user.last_name} {self.specialist.user.first_name}]"""

    class Meta:
        verbose_name = "запись на прием"
        verbose_name_plural = "записи на прием"
