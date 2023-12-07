from django.urls import reverse
from rest_framework import status

from factories import GroupFactory, SpecialistFactory
from testing_system.tests.factories import SessionFactory


def test_get_session_conclusion_for_group_list(api_client, auth_kwargs, specialist):
    sessions = SessionFactory.create_batch(2)
    group = GroupFactory(child_set=[session.child for session in sessions], specialists=specialist)

    url = f"{reverse('conclusions-list')}?group={group.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == len(sessions)
    assert len(response.json()[0]["results"]) == 1


def base_get_session_conclusion_for_certain_child_list(api_client, auth_kwargs, session):
    url = f"{reverse('conclusions-list')}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()[0]["results"]) == 1


def test_get_session_conclusion_for_certain_child_list(api_client, auth_kwargs, specialist, session):
    base_get_session_conclusion_for_certain_child_list(api_client, auth_kwargs(specialist.user), session)


def test_not_specialist_has_access_to_session_conclusion(api_client, auth_kwargs, superuser, session):
    base_get_session_conclusion_for_certain_child_list(api_client, auth_kwargs(superuser), session)


def test_get_session_conclusion_for_group_retrieve(api_client, auth_kwargs, specialist, session):
    url = f"{reverse('conclusions-detail', args=(session.test.id,))}?group={session.child.group.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == session.child.group.child_set.count()


def test_get_session_conclusion_for_certain_child_retrieve(api_client, auth_kwargs, specialist, session):
    url = f"{reverse('conclusions-detail', args=(session.test.id,))}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1


def test_specialist_has_no_access_to_other_child_session_conclusion(api_client, auth_kwargs, group_with_specialist):
    specialist = SpecialistFactory()

    url = f"{reverse('conclusions-list')}?group={group_with_specialist.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_403_FORBIDDEN
