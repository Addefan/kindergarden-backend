from datetime import timedelta, datetime

from django.utils import timezone


def get_tomorrow() -> datetime:
    now = timezone.now()
    tomorrow = now + timedelta(days=1)
    return tomorrow


def is_valid_date(date: str) -> bool:
    try:
        datetime_object = datetime.strptime(date, "%Y-%m-%d")
        return True
    except ValueError:
        return False
