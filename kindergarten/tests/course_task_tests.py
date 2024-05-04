import datetime
from typing import Any

from django.urls import reverse
from rest_framework import status

from children.models import Child
from factories import ChildFactory, ParentFactory
from kindergarten.models import GroupTask, CourseEventTask, CourseEvent
from kindergarten.tests.factories import CourseEventTaskFactory, CourseEventFactory
from parents.models import Parent


def test_create_course_event_task(api_client, auth_kwargs, course_event):
    data: dict[str, Any] = {
        "title": "test",
        "description": "test description",
        "taskfile_set": list(),
        "course_event": course_event.id,
    }
    response = api_client.post(
        reverse("course-tasks-list"), data=data, **auth_kwargs(course_event.course.specialist.user)
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert CourseEventTask.objects.count() == 1


def test_delete_group_task(api_client, auth_kwargs, course_event_task):
    response = api_client.delete(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        **auth_kwargs(course_event_task.course_event.course.specialist.user),
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert GroupTask.objects.count() == 0


def test_update_group_task(api_client, auth_kwargs, course_event_task):
    new_course_event: CourseEvent = CourseEventFactory(course=course_event_task.course_event.course)
    data: dict[str, Any] = {
        "title": "new_title",
        "description": "test description",
        "taskfile_set": list(),
        "course_event": new_course_event.id,
    }
    response = api_client.put(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        data=data,
        **auth_kwargs(course_event_task.course_event.course.specialist.user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("title") == "new_title"
    assert response.json().get("course_event") == new_course_event.id


def test_partial_update_group_task(api_client, auth_kwargs, course_event_task):
    data: dict[str, Any] = {"description": "new desc", "taskfile_set": list()}
    response = api_client.patch(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        data=data,
        **auth_kwargs(course_event_task.course_event.course.specialist.user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("description") == "new desc"


def test_specialist_access(api_client, auth_kwargs, specialist, course_event_task):
    response = api_client.get(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        **auth_kwargs(course_event_task.course_event.course.specialist.user),
    )
    assert response.status_code == status.HTTP_200_OK

    response = api_client.get(
        reverse("course-tasks-detail", args=(course_event_task.id,)), **auth_kwargs(specialist.user)
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_superuser_access(api_client, auth_kwargs, superuser, course_event_task):
    response = api_client.get(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        **auth_kwargs(superuser),
    )
    assert response.status_code == status.HTTP_200_OK


def test_parent_access(api_client, auth_kwargs, child, course_event_task):
    course_event_task.course_event.course.attenders.add(child)
    response = api_client.get(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        **auth_kwargs(child.user),
    )
    assert response.status_code == status.HTTP_200_OK

    parent: Parent = ParentFactory.create()
    response = api_client.get(
        reverse("course-tasks-detail", args=(course_event_task.id,)),
        **auth_kwargs(parent.user),
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_set_group_task_mark(api_client, auth_kwargs, child, course_event_task):
    course_event_task.course_event.course.attenders.add(child)
    data: dict[str, Any] = {"mark": 5, "child": child.id}

    response = api_client.post(
        reverse("course-tasks-set-mark", args=(course_event_task.id,)), data=data, **auth_kwargs(child.user)
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json().get("mark") == 5


def test_set_nonexistent_course_task_mark(api_client, auth_kwargs, child, course_event_task):
    response = api_client.post(reverse("course-tasks-set-mark", args=(99999,)), data=dict(), **auth_kwargs(child.user))

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_group_task_mark(api_client, auth_kwargs, course_event_task_mark):
    response = api_client.get(
        reverse("course-task-marks-detail", args=(course_event_task_mark.id,)),
        **auth_kwargs(course_event_task_mark.assignee),
    )

    assert response.status_code == status.HTTP_200_OK


def test_group_task_mark_retrieve(api_client, auth_kwargs, course_event_task_mark):
    response = api_client.get(
        reverse("course-task-marks-detail", args=(course_event_task_mark.id,)),
        **auth_kwargs(course_event_task_mark.child.user),
    )

    assert response.status_code == status.HTTP_200_OK


def test_group_task_marks_retrieve(api_client, auth_kwargs, course_event_task_mark):
    response = api_client.get(reverse("course-task-marks-list"), **auth_kwargs(course_event_task_mark.child.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
