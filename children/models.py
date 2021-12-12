from django.db import models


# Create your models here.

class Child(models.Model):
    user = models.ForeignKey("users.BaseUser", on_delete=models.SET_NULL, null=True, blank=True)
    group = models.ForeignKey("kindergarten.Group", on_delete=models.CASCADE, null=True, blank=True )
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    patronymic = models.CharField(max_length=255, null=True, blank=True)
    birthdate = models.DateField()
    birth_certificate_scan = models.FileField(upload_to='children/birth_certificate_scans', null=True, blank=True)
    medcomission_scan = models.FileField(upload_to="children/medcomission_scans", null=True, blank=True)
    disability_scan = models.FileField(upload_to="children/disability_scans", null=True, blank=True)
    address_official = models.TextField()
    address_real = models.TextField()
    registration_scan = models.FileField(upload_to='children/registration_scans', null=True, blank=True)


class Anamnesis(models.Model):
    text = models.TextField()
    child = models.OneToOneField("Child", on_delete=models.CASCADE)


class BirthCertificate(models.Model):
    child = models.OneToOneField("Child", on_delete=models.CASCADE)
    series = models.CharField(max_length=30)
    number = models.CharField(max_length=63)
    received_at = models.DateField()
    emitter = models.TextField()


class MedicalData(models.Model):
    child = models.OneToOneField("Child", on_delete=models.CASCADE)
    health_group = models.CharField(max_length=32)
    medical_group_for_physical_education = models.CharField(max_length=32)
    dispansery = models.TextField()
    allergy = models.TextField()
    past_illnesses = models.TextField()
    injuries_and_operations = models.TextField()
    vaccinations = models.TextField()
    mantoux = models.TextField()
    recommendations = models.TextField()


class Application(models.Model):
    class Statuses(models.TextChoices):
        APPROVED = 'approved', "Approved"
        DECLINED = 'declined', "Declined"
        ON_APPROVAL = 'on_approval', "On approval"

    child = models.ForeignKey("Child", on_delete=models.CASCADE)
    is_adapted_study = models.BooleanField()
    is_special_environ = models.BooleanField()
    start_study_at = models.DateField()
    status = models.CharField(max_length=15, choices=Statuses.choices, default=Statuses.ON_APPROVAL)
