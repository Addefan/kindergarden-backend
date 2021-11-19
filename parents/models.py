from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


# Create your models here.

class Parent(models.Model):
    user = models.OneToOneField("users.BaseUser", on_delete=models.CASCADE)
    passport = models.OneToOneField("Passport", on_delete=models.SET_NULL, null=True)
    work_company = models.TextField()
    work_position = models.CharField(max_length=255)
    phone = PhoneNumberField()
    is_adapted_study = models.BooleanField()
    is_special_environ = models.BooleanField()
    medcomission_scan = models.FileField(upload_to="parents/medcomission_scans")
    disability_scan = models.FileField(upload_to="parents/disability_scans")
    start_study_at = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


# Only RF Passport ???
class Passport(models.Model):
    series = models.CharField(max_length=4)  # CharField is used to ensure leading zeros are in their places
    number = models.CharField(max_length=6)
    recieved_at = models.DateField()
    emitter = models.TextField()
    emitter_unit_code = models.CharField(max_length=7)


