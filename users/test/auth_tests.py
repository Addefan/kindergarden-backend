import json

import pytest

from users.models import BaseUser


@pytest.mark.django_db
def test_base_user_creation():
    user = BaseUser.objects.create_user(
        email="carlos@example.com",
        password="mypassword",
        first_name="carlos",
        last_name="Doe",
        patronymic="Smith",
        is_email_confirmed=True,
        role="parent",
    )
    user.is_email_confirmed = True
    user.save()
    return user


@pytest.mark.django_db
def test_login(api_client):
    user = test_base_user_creation()
    email = user.email
    password = "mypassword"

    response = api_client.post("/api/v1/auth/login/", {"email": email, "password": password})

    assert response.status_code == 200


@pytest.mark.django_db
def test_logout(api_client):
    user = test_base_user_creation()
    email = user.email
    password = "mypassword"

    login_response = api_client.post("/api/v1/auth/login/", {"email": email, "password": password})
    assert login_response.status_code == 200

    token = json.loads(login_response.content)["token"]

    response = api_client.post("/api/v1/auth/logout/", HTTP_AUTHORIZATION=f"Token {token}")

    assert response.status_code == 200
