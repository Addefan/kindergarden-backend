import datetime
import re

from django.contrib.auth import login
from rest_framework.authtoken.models import Token

from users.enums import BaseUserRole


def get_current_datetime():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def put_period(instance, attr: str):
    return getattr(instance, attr) + "." if getattr(instance, attr) and getattr(instance, attr)[-1] not in "!?." else ""


def check_user_token(request):
    token = request.GET.get("token", None)
    if token:
        token_object = Token.objects.filter(key=token).first()
        if token_object and token_object.user.role != BaseUserRole.PARENT:
            return token_object
    return None


def login_user(request):
    token_object = check_user_token(request)
    if token_object:
        login(request, token_object.user, backend="django.contrib.auth.backends.ModelBackend")
        return True
    return False


def clean_value(value: str) -> str:
    cleaned_value: list[str] = re.split(r"\s+", value.strip())
    value: str = " ".join(cleaned_value)

    return value
