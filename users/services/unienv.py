import requests

from django.conf import settings
from django.contrib.auth import login
from django.urls import reverse

from users.models import BaseUser


def _get_redirect_uri(request) -> str:
    return request.build_absolute_uri(reverse("oauth_callback"))


def get_token(request, code: str) -> str:
    response = requests.post(
        f"{settings.UNIENV_HOST}/oauth/token/",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "client_id": settings.UNIENV_CLIENT_ID,
            "client_secret": settings.UNIENV_CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": _get_redirect_uri(request),
        },
    )
    response.raise_for_status()
    response_data = response.json()

    return response_data["access_token"]


def get_profile(token: str) -> dict:
    response = requests.get(f"{settings.UNIENV_HOST}/api/v1.0/profile/", headers={"Authorization": f"Bearer {token}"})
    response.raise_for_status()

    return response.json()


def login_with_unienv_user_profile(request, unienv_user_profile: dict) -> None:
    role = unienv_user_profile.get("role", None)
    first_name = unienv_user_profile.get("first_name", None)
    last_name = unienv_user_profile.get("last_name", None)
    middle_name = unienv_user_profile.get("middle_name", None)
    email = unienv_user_profile.get("email", None)

    if role != "student":
        user, _ = BaseUser.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'patronymic': middle_name,
                'role': role,
            })
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
