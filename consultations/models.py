import pytz
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from consultations.enums import AppointmentType
from staff.models import Specialist


class Appointment(models.Model):
    full_name = models.CharField(max_length=255)
    phone_number = PhoneNumberField(region="RU")
    email = models.EmailField(max_length=255)
    child_age = models.IntegerField(validators=(MinValueValidator(0), MaxValueValidator(8)))
    reason = models.TextField(blank=True, null=True)
    specialist = models.ForeignKey(Specialist, on_delete=models.CASCADE, related_name="consultations")
    type = models.CharField(choices=AppointmentType.choices, max_length=31, default=AppointmentType.consultation)
    start_time = models.DateTimeField(blank=True, null=True)
    end_time = models.DateTimeField(blank=True, null=True)

    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError({"start_time": "'start_time' have to be less than 'end_time'"})

        return super(Appointment, self).clean()

    def __str__(self):
        appointment_time = (
            self.start_time.astimezone(pytz.timezone("Europe/Moscow")).strftime("%d.%m.%Y, %H:%M")
            if self.start_time
            else ""
        )
        return f"""{self.get_type_display()} {appointment_time} [{self.specialist.user.last_name} {self.specialist.user.first_name}]"""

    class Meta:
        verbose_name = "запись на прием"
        verbose_name_plural = "записи на прием"
