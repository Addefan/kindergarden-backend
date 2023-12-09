from django.urls import reverse
from rest_framework import status


def test_all_lessons_list_api_view(api_client, parent, auth_kwargs):
    response = api_client.get(reverse("lessons"), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_all_lessons_list_api_view_not_authorized(api_client):
    response = api_client.get(reverse("lessons"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
