from datetime import datetime

import pytest
from django.urls import reverse

from consultations.services import MOSCOW_TZ
from factories import GroupFactory
from testing_system.tests.factories import SessionFactory


class TestQuestionViewSet:
    def test_question_list(self, api_client, auth_kwargs, question):
        response = api_client.get(reverse("question-list", args=(question.test.id,)), **auth_kwargs)

        assert response.status_code == 200
        assert len(response.json()) > 0

    def test_interpretation_ranges_create(self, api_client, auth_kwargs, test):
        data_post = {
            "test": test.id,
            "name": "question for test",
            "order": 1,
            "type": "select",
            "is_required": True,
            "variants": [],
        }
        response = api_client.post(reverse("question-list", args=(test.id,)), data=data_post, **auth_kwargs)

        assert response.status_code == 201, response.content

    def test_interpretation_ranges_retrieve(self, api_client, auth_kwargs, question):
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.get(url, **auth_kwargs)

        assert response.status_code == 200
        assert response.json()["id"] == question.id

    def test_interpretation_ranges_update(self, api_client, auth_kwargs, question):
        data_put = {
            "test": question.test.id,
            "name": "new question",
            "order": 1,
            "type": "select",
            "is_required": True,
            "variants": [],
        }
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.put(url, data=data_put, **auth_kwargs)

        assert response.status_code == 200
        assert response.json()["name"] == "new question"

    def test_interpretation_ranges_partial_update(self, api_client, auth_kwargs, question):
        data_patch = {"name": "partial_update"}
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.patch(url, data=data_patch, **auth_kwargs)

        assert response.status_code == 200
        assert response.json()["name"] == "partial_update"

    def test_interpretation_ranges_destroy(self, api_client, auth_kwargs, question):
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.delete(url, **auth_kwargs)

        assert response.status_code == 204


class TestInterpretationRangesViewSet:
    def test_interpretation_ranges_list(self, api_client, auth_kwargs, interpretation_ranges):
        response = api_client.get(reverse("range-list", args=(interpretation_ranges.test.id,)), **auth_kwargs)

        assert response.status_code == 200
        assert len(response.json()) > 0

    def test_interpretation_ranges_create(self, api_client, auth_kwargs, test):
        data_post = {"test": test.id, "interpretation_text": "interpretation text", "score_from": 0, "score_to": 5}
        response = api_client.post(reverse("range-list", args=(test.id,)), data=data_post, **auth_kwargs)

        assert response.status_code == 201, response.content

    def test_interpretation_ranges_retrieve(self, api_client, auth_kwargs, interpretation_ranges):
        url = reverse("range-detail", kwargs={"test_id": interpretation_ranges.test.id, "pk": interpretation_ranges.id})
        response = api_client.get(url, **auth_kwargs)

        assert response.status_code == 200
        assert response.json()["id"] == interpretation_ranges.id

    def test_interpretation_ranges_update(self, api_client, auth_kwargs, interpretation_ranges):
        data_put = {
            "test": interpretation_ranges.test.id,
            "interpretation_text": "new text",
            "score_from": 0,
            "score_to": 5,
        }
        url = reverse("range-detail", kwargs={"test_id": interpretation_ranges.test.id, "pk": interpretation_ranges.id})
        response = api_client.put(url, data=data_put, **auth_kwargs)

        assert response.status_code == 200
        assert response.json()["interpretation_text"] == "new text"

    def test_interpretation_ranges_partial_update(self, api_client, auth_kwargs, interpretation_ranges):
        data_patch = {"interpretation_text": "partial_update"}
        url = reverse("range-detail", kwargs={"test_id": interpretation_ranges.test.id, "pk": interpretation_ranges.id})
        response = api_client.patch(url, data=data_patch, **auth_kwargs)

        assert response.status_code == 200
        assert response.json()["interpretation_text"] == "partial_update"

    def test_interpretation_ranges_destroy(self, api_client, auth_kwargs, interpretation_ranges):
        url = reverse("range-detail", kwargs={"test_id": interpretation_ranges.test.id, "pk": interpretation_ranges.id})
        response = api_client.delete(url, **auth_kwargs)

        assert response.status_code == 204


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


def test_get_main_diagnostics(api_client, auth_kwargs, test):
    response = api_client.get(reverse("diagnostics_list"), **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()) > 0


def test_get_main_diagnostics_sessions_group_by_month_for_year(api_client, auth_kwargs, test, child):
    for month in range(1, 13, 4):
        SessionFactory.create(test=test, child=child, started_at=datetime(2000, month, 1).astimezone(MOSCOW_TZ))
    url = f"{reverse('child_radar_chart')}?child_id={child.id}"
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == 200
    assert len(response.json()[0]["sessions_grouped_by_month"]) == 3
