from django.db import models


class Notification(models.Model):
    user_id = models.BigIntegerField(null=False)
    title = models.CharField(max_length=150, null=False)
    text = models.TextField(null=False)
    link = models.URLField(null=False)
    is_read = models.BooleanField(default=False, null=True)
