from typing import Any

from django.shortcuts import reverse
from rest_framework import status

from factories import SpecialistFactory, ParentFactory
from kindergarten.tests.factories import LessonFactory, HomeWorkFactory
from parents.models import Parent
from staff.models import Specialist


def test_get_lesson(api_client, auth_kwargs, lesson):
    response = api_client.get(reverse("lessons-detail", args=(lesson.id,)), **auth_kwargs(lesson.specialist.user))

    assert response.status_code == status.HTTP_200_OK


def test_get_lessons(api_client, auth_kwargs, admin_user):
    LessonFactory.create_batch(5)
    response = api_client.get(reverse("lessons-list"), **auth_kwargs(admin_user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 5


def test_create_lesson(api_client, auth_kwargs, specialist, child, educational_area):
    data: dict[str, Any] = {
        "title": "ypok",
        "description": "test",
        "specialist": specialist.id,
        "is_individual": True,
        "group": None,
        "child": child.id,
        "start_date": "2023-12-12",
        "start_time": "15:00:00",
        "finish_time": "16:00:00",
        "educational_area": educational_area.id,
    }
    response = api_client.post(reverse("lessons-list"), data=data, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_201_CREATED


def test_delete_lesson(api_client, auth_kwargs, lesson):
    response = api_client.delete(reverse("lessons-detail", args=(lesson.id,)), **auth_kwargs(lesson.specialist.user))

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_filter_depending_on_role(api_client, auth_kwargs, lesson):
    parent: Parent = ParentFactory()
    parent_response = api_client.get(reverse("lessons-list"), **auth_kwargs(parent.user))
    specialist_response = api_client.get(reverse("lessons-list"), **auth_kwargs(lesson.specialist.user))

    assert parent_response.status_code == status.HTTP_200_OK
    assert specialist_response.status_code == status.HTTP_200_OK
    assert len(parent_response.json()) == 0
    assert len(specialist_response.json()) == 1


def test_lesson_partial_update(api_client, auth_kwargs, lesson, child):
    data: dict[str, Any] = {
        "title": "new title",
        "description": "test",
        "start_time": "15:00:00",
        "finish_time": "16:00:00",
        "is_individual": True,
        "child": child.id,
    }
    response = api_client.patch(
        reverse("lessons-detail", args=(lesson.id,)), data=data, **auth_kwargs(lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_lesson_update(api_client, auth_kwargs, lesson, child):
    data: dict[str, Any] = {
        "title": "new title",
        "description": "test",
        "start_time": "15:00:00",
        "finish_time": "16:00:00",
        "is_individual": True,
        "child": child.id,
    }
    response = api_client.put(
        reverse("lessons-detail", args=(lesson.id,)), data=data, **auth_kwargs(lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("title") == "new title"


def test_parent_unpermitted_action(api_client, auth_kwargs, lesson):
    data: dict[str, Any] = {
        "title": "title",
        "description": "test",
        "start_time": "15:00:00",
        "finish_time": "16:00:00",
    }
    response = api_client.patch(
        reverse("lessons-detail", args=(lesson.id,)), data=data, **auth_kwargs(lesson.child.user)
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_get_homework(api_client, auth_kwargs, homework):
    response = api_client.get(
        reverse("home-works-detail", args=(homework.id,)), **auth_kwargs(homework.lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_get_homeworks(api_client, auth_kwargs, admin_user):
    HomeWorkFactory.create_batch(5)
    response = api_client.get(reverse("home-works-list"), **auth_kwargs(admin_user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 5


def test_create_homework(api_client, auth_kwargs, specialist, lesson):
    data: dict[str, Any] = {"lesson": lesson.id, "title": "title"}
    response = api_client.post(reverse("home-works-list"), data=data, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_201_CREATED


def test_delete_homework(api_client, auth_kwargs, homework):
    response = api_client.delete(
        reverse("home-works-detail", args=(homework.id,)), **auth_kwargs(homework.lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_homework_partial_update(api_client, auth_kwargs, homework):
    data: dict[str, Any] = {"title": "new title"}
    response = api_client.patch(
        reverse("home-works-detail", args=(homework.id,)), data=data, **auth_kwargs(homework.lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_homework_parent_unpermitted_action(api_client, auth_kwargs, homework, parent):
    data: dict[str, Any] = {"title": "title"}
    response = api_client.patch(
        reverse("home-works-detail", args=(homework.id,)), data=data, **auth_kwargs(parent.user)
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_organized_educational_activity_retrieve(api_client, auth_kwargs, organized_educational_activity):
    response = api_client.get(
        reverse("organized_educational_activities", args=(organized_educational_activity.lesson.id,)),
        **auth_kwargs(organized_educational_activity.lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1


def test_organized_educational_activity_create(api_client, auth_kwargs, lesson):
    data: dict = {"title": "title", "theme": "theme", "purpose": "purpose", "literature": "literature"}
    response = api_client.post(
        reverse("organized_educational_activities", args=(lesson.id,)),
        data=[data],
        **auth_kwargs(lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
    assert response.json().pop().get("title") == "title"


def test_organized_educational_activity_delete(api_client, auth_kwargs, organized_educational_activity):
    response = api_client.delete(
        reverse(
            "delete_educational_activities",
            args=(organized_educational_activity.lesson.id, organized_educational_activity.id),
        ),
        **auth_kwargs(organized_educational_activity.lesson.specialist.user)
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_lesson_comment_specialist_access(api_client, auth_kwargs, lesson_comment, specialist):
    response = api_client.get(reverse("lesson-comment-list"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("count") == 1


def test_lesson_comment_parent_access(api_client, auth_kwargs, lesson_comment, parent):
    response = api_client.get(reverse("lesson-comment-list"), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("count") == 0


def test_lesson_comment_superuser_access(api_client, auth_kwargs, lesson_comment, superuser):
    response = api_client.get(reverse("lesson-comment-list"), **auth_kwargs(superuser))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("count") == 1


def test_lesson_comment_detail(api_client, auth_kwargs, lesson_comment, specialist):
    response = api_client.get(
        reverse("lesson-comment-detail", args=(lesson_comment.id,)), **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("text") == lesson_comment.text


def test_parent_lessons_list(api_client, parent, auth_kwargs, lesson):
    response = api_client.get(reverse("lessons"), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_unauthorized_lessons_list(api_client):
    response = api_client.get(reverse("lessons"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_specialist_lessons_list(api_client, auth_kwargs, specialist, lesson):
    response = api_client.get(reverse("lessons"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
