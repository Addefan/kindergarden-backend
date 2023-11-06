import pytest
from django.urls import reverse

from factories import GroupFactory
from testing_system.tests.factories import SessionFactory


def test_diagnostics_list(api_client, auth_kwargs, test, child):
    # replaced "test" with "diagnostics" to simplify understanding

    url = f"{reverse('test-list')}?child_id={child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) > 0


def test_aggregated_by_child_session_for_group_list(api_client, auth_kwargs):
    sessions = SessionFactory.create_batch(2)
    group = GroupFactory(child_set=[session.child for session in sessions])

    url = f"{reverse('sessions-list')}?group={group.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) == group.child_set.count()

    response_children_id = [child["id"] for child in response.json()]
    children_id = [session.child.id for session in sessions]

    assert response_children_id.sort() == children_id.sort()


def test_aggregated_by_child_session_for_certain_child_list(api_client, auth_kwargs, session):
    url = f"{reverse('sessions-list')}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) > 0
    assert response.json()[0]["id"] == session.child.id


def test_aggregated_by_child_session_for_group_retrieve(api_client, auth_kwargs, session_with_answer):
    url = (
        f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?group={session_with_answer.child.group.id}"
    )
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) == session_with_answer.test.questions.count()


def test_aggregated_by_child_session_for_certain_child_retrieve(api_client, auth_kwargs, session_with_answer):
    url = f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?child={session_with_answer.child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) == session_with_answer.test.questions.count()
    assert len(response.json()[0]["results"]) == 1


@pytest.mark.xfail
def test_session_conclusion_for_group_list(api_client, auth_kwargs):
    sessions = SessionFactory.create_batch(2)
    group = GroupFactory(child_set=[session.child for session in sessions])

    url = f"{reverse('conclusions-list')}?group={group.id}"
    response = api_client.get(url, **auth_kwargs)
    assert response.status_code == 200
    assert len(response.json()) == len(sessions)

    response_children_id = [child["id"] for child in response.json()]
    children_id = [session.child.id for session in sessions]

    assert response_children_id.sort() == children_id.sort()


@pytest.mark.xfail
def test_session_conclusion_for_certain_child_list(api_client, auth_kwargs, session):
    url = f"{reverse('conclusions-list')}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) > 0
    assert response.json()[0]["score_count"] == session.child.id


def test_session_conclusion_for_group_retrieve(api_client, auth_kwargs, session):
    url = f"{reverse('conclusions-detail', args=(session.test.id,))}?group={session.child.group.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) == session.child.group.child_set.count()


def test_session_conclusion_for_certain_child_retrieve(api_client, auth_kwargs, session):
    url = f"{reverse('conclusions-detail', args=(session.test.id,))}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) == 1


# class TestDiagnosticsViewsSet:
#     # replaced "test" with "diagnostics" to simplify understanding
#
#     endpoint = reverse("test")
#
#     def test_diagnostics_list(self, api_client):
#         diagnostics = TestFactory()
#
#     def test_diagnostics_create(self, api_client):
#         ...
#
#     def test_diagnostics_retrieve(self, api_client):
#         ...
#
#     def test_diagnostics_update(self, api_client):
#         ...
#
#     def test_diagnostics_partial_update(self, api_client):
#         ...
#
#     def test_diagnostics_destroy(self, api_client):
#         ...
