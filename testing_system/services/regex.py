import re
from re import Pattern, compile

from django.conf import settings


def clean_value(value: str) -> str:
    cleaned_value: list[str] = re.split(r"\s+", value.strip())
    value: str = "".join(cleaned_value)

    return value


def compile_ulr_regex_patterns(attr: str) -> list[Pattern]:
    compiled_urls: list[Pattern] = []
    if hasattr(settings, attr):
        compiled_urls.extend([compile(expr) for expr in getattr(settings, attr)])
    return compiled_urls
