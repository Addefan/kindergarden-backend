from datetime import date

from django.urls import reverse
from django.utils.http import urlencode
from rest_framework import status

from factories import GroupFactory
from kindergarten.tests.factories import CourseFactory, CourseEventFactory


def get_url(base_url, query_params: dict) -> str:
    return f"{base_url}?{urlencode(query_params)}"


def test_group_list_specialist_retrieve(api_client, auth_kwargs, specialist):
    GroupFactory.create(specialists=specialist.id)
    response = api_client.get(reverse("groups-list"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_group_list_parent_retrieve(api_client, auth_kwargs, parent, specialist):
    GroupFactory.create(specialists=specialist.id)
    response = api_client.get(reverse("groups-list"), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_group_list_superuser_retrieve(api_client, auth_kwargs, specialist, superuser):
    GroupFactory.create(specialists=specialist.id)
    response = api_client.get(reverse("groups-list"), **auth_kwargs(superuser))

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


def test_course_list_retrieve(api_client, auth_kwargs, course):
    response = api_client.get(reverse("courses-list"), **auth_kwargs(course.specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_course_retrieve(api_client, auth_kwargs, course):
    response = api_client.get(
        reverse("courses-detail", kwargs={"pk": course.id}), **auth_kwargs(course.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("title") == course.title


def test_course_filtered_retrieve(api_client, auth_kwargs):
    courses = CourseFactory.create_batch(size=5)

    filled_url = get_url(reverse("courses-list"), {"id": courses[1].id, "title": courses[1].title})
    filled_response = api_client.get(filled_url, **auth_kwargs(courses[1].specialist.user))

    empty_url = get_url(reverse("courses-list"), {"start_date": date(1900, 1, 1)})
    empty_response = api_client.get(empty_url, **auth_kwargs(courses[2].specialist.user))

    assert filled_response.status_code == status.HTTP_200_OK
    assert empty_response.status_code == status.HTTP_200_OK
    assert filled_response.json().get("results")[0].get("id") == courses[1].id
    assert not empty_response.json().get("results")


def test_get_course_events(api_client, auth_kwargs, course_event):
    response = api_client.get(reverse("course-events-list"), **auth_kwargs(course_event.course.specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_filtered_get_course_events(api_client, auth_kwargs, course_event):
    CourseEventFactory.create_batch(5)
    query_params: dict[str, str | int] = {"course": course_event.course.id, "search": course_event.course.title}
    url: str = get_url(reverse("course-events-list"), query_params)
    response = api_client.get(url, **auth_kwargs(course_event.course.specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1
