from django.db import models


# Create your models here.

class JsonAnswerModel(models.Model):
    json_string = models.TextField()
