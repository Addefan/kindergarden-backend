import datetime

from django.contrib.auth import login
from rest_framework.authtoken.models import Token

from users.enums import BaseUserRole


def get_current_datetime():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def check_user_token(request):
    token = request.GET.get("token", None)
    if token:
        token_object = Token.objects.filter(key=token).first()
        if token_object and token_object.user.role != BaseUserRole.PARENT:
            return True, token_object
    return False, None


def login_user(request):
    is_token_valid, token_object = check_user_token(request)
    if is_token_valid:
        login(request, token_object.user, backend="django.contrib.auth.backends.ModelBackend")
        return True
    return False
