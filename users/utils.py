from datetime import timedelta, datetime

from django.utils import timezone


def get_tomorrow() -> datetime:
    now = timezone.now()
    tomorrow = now + timedelta(days=1)
    return tomorrow
