from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


# Create your models here.

class Parent(models.Model):
    user = models.ForeignKey("users.BaseUser", on_delete=models.CASCADE)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    patronymic = models.CharField(max_length=255, null=True, blank=True)
    role = models.CharField(max_length=64)
    work_company = models.TextField()
    work_position = models.CharField(max_length=255)
    phone = PhoneNumberField()
    is_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


# Only RF Passport ???
class Passport(models.Model):
    parent = models.OneToOneField('Parent', on_delete=models.CASCADE)
    series = models.CharField(max_length=4)  # CharField is used to ensure leading zeros are in their places
    number = models.CharField(max_length=6)
    received_at = models.DateField()
    emitter = models.TextField()
    emitter_unit_code = models.CharField(max_length=7)
