from django.db import models


class Notification(models.Model):
    user_id = models.BigIntegerField(null=False)
    title = models.CharField(max_length=150, null=False)
    text = models.TextField(null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=15, null=False)
    is_read = models.BooleanField(default=False, null=True)