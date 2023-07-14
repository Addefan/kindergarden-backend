import re
from re import Pattern, compile

from django.conf import settings


def clean_value(value: str) -> str:
    cleaned_value: list[str] = re.split(r"\s+", value.strip())
    value: str = "".join(cleaned_value)

    return value
