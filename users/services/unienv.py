from typing import Optional
import requests

from django.conf import settings
from django.urls import reverse

from staff.models import Specialist
from users.enums import BaseUserRole
from users.models import BaseUser


def get_redirect_uri(request) -> str:
    return request.build_absolute_uri(reverse("oauth_callback"))


def get_token_from_unienv(request, code: str) -> str:
    response = requests.post(
        f"{settings.UNIENV_HOST}/oauth/token/",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "client_id": settings.UNIENV_CLIENT_ID,
            "client_secret": settings.UNIENV_CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": get_redirect_uri(request),
        },
    )
    response.raise_for_status()
    response_data = response.json()

    return response_data["access_token"]


def get_profile_from_unienv(token: str) -> dict:
    response = requests.get(f"{settings.UNIENV_HOST}/api/v1.0/profile/", headers={"Authorization": f"Bearer {token}"})
    response.raise_for_status()

    return response.json()


def get_user_from_unienv(unienv_user_profile: dict) -> Optional[BaseUser]:
    role = unienv_user_profile.get("role")
    first_name = unienv_user_profile.get("first_name")
    last_name = unienv_user_profile.get("last_name")
    middle_name = unienv_user_profile.get("middle_name")
    email = unienv_user_profile.get("email")
    kpfu_employee_page_url = unienv_user_profile.get("kpfu_employee_page_url")
    photo_url = unienv_user_profile.get("photo_url")

    if role != "student":
        defaults = {
            "first_name": first_name,
            "last_name": last_name,
            "patronymic": middle_name,
            "role": BaseUserRole.SPECIALIST,
            "is_email_confirmed": True,
            "photo_url": photo_url,
        }
        username = email.split("@")[0].lower()

        try:
            user = BaseUser.objects.get(username=username)
            for key, value in defaults.items():
                setattr(user, key, value)
            user.save()
        except BaseUser.DoesNotExist:
            extra_values = {"username": username, "email": email}
            defaults.update(extra_values)
            user = BaseUser(**defaults)
            user.save()

        Specialist.objects.update_or_create(user=user, defaults={"kpfu_employee_page_url": kpfu_employee_page_url})

        return user
