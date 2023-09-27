from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from staff.models import Specialist


class Consultation(models.Model):
    full_name = models.CharField(max_length=255)
    phone_number = PhoneNumberField(region="RU")
    email = models.EmailField(max_length=255)
    child_age = models.IntegerField(validators=(MinValueValidator(0), MaxValueValidator(8)))
    reason = models.TextField(blank=True, null=True)
    specialist = models.ForeignKey(Specialist, on_delete=models.CASCADE, related_name="consultations")
    start_time = models.DateTimeField(blank=True, null=True)
    end_time = models.DateTimeField(blank=True, null=True)
