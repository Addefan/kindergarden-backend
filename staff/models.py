from django.db import models


# Create your models here.


class Specialist(models.Model):
    #  to be extended
    user = models.OneToOneField("users.BaseUser", on_delete=models.CASCADE)
    position = models.TextField()


class Supervisor(models.Model):
    user = models.OneToOneField("users.BaseUser", on_delete=models.CASCADE)
    position = models.TextField()
