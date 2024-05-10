import datetime
from typing import Any

from django.urls import reverse
from rest_framework import status

from children.models import Child
from factories import ChildFactory, ParentFactory
from kindergarten.models import GroupTask
from parents.models import Parent


def test_create_group_task(api_client, auth_kwargs, specialist, group):
    data: dict[str, Any] = {
        "group": group.id,
        "date": group.created_at,
        "title": "test",
        "description": "test description",
        "asssignee": specialist.id,
        "taskfile_set": list(),
    }
    response = api_client.post(reverse("group-tasks-list"), data=data, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_201_CREATED
    assert GroupTask.objects.count() == 1


def test_delete_group_task(api_client, auth_kwargs, group_task):
    response = api_client.delete(
        reverse("group-tasks-detail", args=(group_task.id,)), **auth_kwargs(group_task.assignee.user)
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert GroupTask.objects.count() == 0


def test_update_group_task(api_client, auth_kwargs, specialist, group_task):
    data: dict[str, Any] = {
        "group": group_task.group.id,
        "date": datetime.date.today(),
        "assignee": group_task.assignee.id,
        "title": "title",
        "description": "description",
        "taskfile_set": list(),
    }
    response = api_client.put(
        reverse("group-tasks-detail", args=(group_task.id,)),
        data=data,
        **auth_kwargs(group_task.assignee.user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("title") == "title"
    assert response.json().get("description") == "description"


def test_partial_update_group_task(api_client, auth_kwargs, group, group_task):
    date: datetime.date = datetime.date.today() + datetime.timedelta(days=1)
    data: dict[str, Any] = {"group": group.id, "date": date, "taskfile_set": list()}
    response = api_client.patch(
        reverse("group-tasks-detail", args=(group_task.id,)),
        data=data,
        **auth_kwargs(group_task.assignee.user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("group") == group.id
    assert response.json().get("date") == date.strftime("%Y-%m-%d")


def test_specialist_access(api_client, auth_kwargs, specialist, group_task):
    response = api_client.get(
        reverse("group-tasks-detail", args=(group_task.id,)), **auth_kwargs(group_task.assignee.user)
    )
    group_task.delete()

    assert response.status_code == status.HTTP_200_OK

    response = api_client.get(reverse("group-tasks-detail", args=(group_task.id,)), **auth_kwargs(specialist.user))
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_parent_access(api_client, auth_kwargs, group_task, parent):
    response = api_client.get(reverse("group-tasks-detail", args=(group_task.id,)), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_superuser_access(api_client, auth_kwargs, group_task, superuser, parent):
    response = api_client.get(reverse("group-tasks-detail", args=(group_task.id,)), **auth_kwargs(superuser))

    assert response.status_code == status.HTTP_200_OK


def test_set_group_task_mark(api_client, auth_kwargs, group_task):
    child: Child = ChildFactory(group=group_task.group)
    data: dict[str, Any] = {"mark": 5, "child": child.id}

    response = api_client.post(
        reverse("group-tasks-set-mark", args=(group_task.id,)), data=data, **auth_kwargs(child.user)
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json().get("mark") == 5

    response = api_client.post(reverse("group-tasks-set-mark", args=(9999,)), data=data, **auth_kwargs(child.user))

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_group_task_mark(api_client, auth_kwargs, group_task_mark):
    response = api_client.get(
        reverse("group-task-marks-detail", args=(group_task_mark.id,)), **auth_kwargs(group_task_mark.assignee)
    )

    assert response.status_code == status.HTTP_200_OK


def test_group_task_mark_retrieve(api_client, auth_kwargs, group_task_mark):
    response = api_client.get(
        reverse("group-task-marks-detail", args=(group_task_mark.id,)), **auth_kwargs(group_task_mark.child.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_group_task_marks_retrieve(api_client, auth_kwargs, group_task_mark):
    response = api_client.get(reverse("group-task-marks-list"), **auth_kwargs(group_task_mark.child.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
