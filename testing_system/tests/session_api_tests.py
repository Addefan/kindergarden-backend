from django.urls import reverse
from rest_framework import status

from factories import GroupFactory
from testing_system.tests.factories import SessionFactory


def test_get_aggregated_by_child_session_for_group_list(api_client, auth_kwargs, specialist):
    sessions = SessionFactory.create_batch(2)
    group = GroupFactory(child_set=[session.child for session in sessions], specialists=specialist)

    url = f"{reverse('sessions-list')}?group={group.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == len(sessions)


def test_get_aggregated_by_child_session_for_certain_child_list(api_client, auth_kwargs, specialist, session):
    url = f"{reverse('sessions-list')}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()[0]["id"] == session.child.id


def test_get_aggregated_by_child_session_for_group_retrieve(api_client, auth_kwargs, specialist, session_with_answer):
    session_with_answer.child.group.specialists.add(specialist)
    url = (
        f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?group={session_with_answer.child.group.id}"
    )
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == session_with_answer.test.questions.count()


def test_get_aggregated_by_child_session_for_certain_child_retrieve(
    api_client, auth_kwargs, specialist, session_with_answer
):
    session_with_answer.child.group.specialists.add(specialist)
    url = f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?child={session_with_answer.child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == session_with_answer.test.questions.count()
    assert len(response.json()[0]["results"]) == 1


def test_not_specialist_has_access_to_aggregated_session(api_client, auth_kwargs, superuser, session_with_answer):
    url = (
        f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?group={session_with_answer.child.group.id}"
    )
    response = api_client.get(url, **auth_kwargs(superuser))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == session_with_answer.test.questions.count()
