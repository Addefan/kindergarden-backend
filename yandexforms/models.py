from django.db import models


# Create your models here.

class Form(models.Model):
    form_id = models.CharField(max_length=255, unique=True)
    title = models.TextField()


class Answer(models.Model):
    form = models.ForeignKey('Form', on_delete=models.CASCADE)
    question = models.TextField()
    answer = models.TextField()