from django.test import override_settings
from django.urls import reverse
from django.utils.http import urlencode
from rest_framework import status

from factories import GroupFactory


def get_url(base_url, query_params: dict) -> str:
    return f"{base_url}?{urlencode(query_params)}"


def test_group_list_retrieve(api_client, auth_kwargs, specialist):
    GroupFactory.create(specialists=specialist.id)
    response = api_client.get(reverse("groups-list"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_group_filtered_list_retrieve(api_client, auth_kwargs, specialist):
    GroupFactory.create(specialists=specialist.id)
    filtering_group = GroupFactory.create(specialists=specialist.id)
    url = get_url(reverse("groups-list"), query_params={"name": filtering_group.name})
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_group_retrieve(api_client, auth_kwargs, specialist):
    group = GroupFactory.create(specialists=specialist.id)
    response = api_client.get(reverse("groups-detail", kwargs={"pk": group.id}), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("name") == group.name


@override_settings(CELERY_TASK_ALWAYS_EAGER=True)
def test_course_list_retrieve(api_client, auth_kwargs, course):
    response = api_client.get(reverse("courses-list"), **auth_kwargs(course.specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


@override_settings(CELERY_TASK_ALWAYS_EAGER=True)
def test_course_retrieve(api_client, auth_kwargs, course):
    response = api_client.get(
        reverse("courses-detail", kwargs={"pk": course.id}), **auth_kwargs(course.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("title") == course.title
