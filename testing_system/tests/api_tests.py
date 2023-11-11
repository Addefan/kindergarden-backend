from datetime import datetime

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token

from consultations.services import MOSCOW_TZ
from factories import GroupFactory
from testing_system.tests.factories import SessionFactory


def test_redirect_to_testing_system_from_frontend(api_client, user_for_specialist_creation):
    token = Token.objects.create(user=user_for_specialist_creation)
    response = api_client.get(f"{reverse('login_check')}?token={token.key}")

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == reverse("test_list")


class TestQuestionViewSet:
    def test_get_questions(self, api_client, auth_kwargs, specialist, question):
        response = api_client.get(reverse("question-list", args=(question.test.id,)), **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) > 0

    def test_create_question(self, api_client, auth_kwargs, specialist, test):
        data_post = {
            "test": test.id,
            "name": "question for test",
            "order": 1,
            "type": "select",
            "is_required": True,
            "variants": [],
        }
        response = api_client.post(
            reverse("question-list", args=(test.id,)), data=data_post, **auth_kwargs(specialist.user)
        )

        assert response.status_code == status.HTTP_201_CREATED, response.content

    def test_get_question(self, api_client, auth_kwargs, specialist, question):
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.get(url, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == question.id

    def test_update_question(self, api_client, auth_kwargs, specialist, question):
        data_put = {
            "test": question.test.id,
            "name": "new question",
            "order": 1,
            "type": "select",
            "is_required": True,
            "variants": [],
        }
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.put(url, data=data_put, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        question.refresh_from_db()
        assert question.name == "new question"

    def test_partial_update_question(self, api_client, auth_kwargs, specialist, question):
        data_patch = {"name": "partial_update"}
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.patch(url, data=data_patch, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        question.refresh_from_db()
        assert question.name == "partial_update"

    def test_destroy_question(self, api_client, auth_kwargs, specialist, question):
        url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
        response = api_client.delete(url, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_204_NO_CONTENT


class TestInterpretationRangesViewSet:
    def test_get_interpretation_ranges(self, api_client, auth_kwargs, specialist, interpretation_range):
        response = api_client.get(
            reverse("range-list", args=(interpretation_range.test.id,)), **auth_kwargs(specialist.user)
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) > 0

    def test_create_interpretation_range(self, api_client, auth_kwargs, specialist, test):
        data_post = {"test": test.id, "interpretation_text": "interpretation text", "score_from": 0, "score_to": 5}
        response = api_client.post(
            reverse("range-list", args=(test.id,)), data=data_post, **auth_kwargs(specialist.user)
        )

        assert response.status_code == status.HTTP_201_CREATED, response.content

    def test_get_interpretation_range(self, api_client, auth_kwargs, specialist, interpretation_range):
        url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
        response = api_client.get(url, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == interpretation_range.id

    def test_update_interpretation_range(self, api_client, auth_kwargs, specialist, interpretation_range):
        data_put = {
            "test": interpretation_range.test.id,
            "interpretation_text": "new text",
            "score_from": 0,
            "score_to": 5,
        }
        url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
        response = api_client.put(url, data=data_put, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        interpretation_range.refresh_from_db()
        assert interpretation_range.interpretation_text == "new text"

    def test_partial_update_interpretation_range(self, api_client, auth_kwargs, specialist, interpretation_range):
        data_patch = {"interpretation_text": "partial_update"}
        url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
        response = api_client.patch(url, data=data_patch, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        interpretation_range.refresh_from_db()
        assert interpretation_range.interpretation_text == "partial_update"

    def test_destroy_interpretation_range(self, api_client, auth_kwargs, specialist, interpretation_range):
        url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
        response = api_client.delete(url, **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_204_NO_CONTENT


def test_get_tests_list(api_client, auth_kwargs, specialist, test, child):
    url = f"{reverse('test-list')}?child_id={child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_get_aggregated_by_child_session_for_group_list(api_client, auth_kwargs, specialist):
    sessions = SessionFactory.create_batch(2)
    group = GroupFactory(child_set=[session.child for session in sessions])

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
    url = (
        f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?group={session_with_answer.child.group.id}"
    )
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == session_with_answer.test.questions.count()


def test_get_aggregated_by_child_session_for_certain_child_retrieve(
    api_client, auth_kwargs, specialist, session_with_answer
):
    url = f"{reverse('sessions-detail', args=(session_with_answer.test.id,))}?child={session_with_answer.child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == session_with_answer.test.questions.count()
    assert len(response.json()[0]["results"]) == 1


def test_get_session_conclusion_for_group_list(api_client, auth_kwargs, specialist):
    sessions = SessionFactory.create_batch(2)
    group = GroupFactory(child_set=[session.child for session in sessions])

    url = f"{reverse('conclusions-list')}?group={group.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == len(sessions)
    assert len(response.json()[0]["results"]) == 1


def test_get_session_conclusion_for_certain_child_list(api_client, auth_kwargs, specialist, session):
    url = f"{reverse('conclusions-list')}?child={session.child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()[0]["results"]) == 1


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


def test_get_main_diagnostics(api_client, auth_kwargs, specialist, test):
    response = api_client.get(reverse("diagnostics_list"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_get_main_diagnostics_sessions_group_by_month_for_year(api_client, auth_kwargs, specialist, test, child):
    for month in range(1, 12, 4):
        SessionFactory.create(test=test, child=child, started_at=datetime(2000, month, 1).astimezone(MOSCOW_TZ))
    url = f"{reverse('child_radar_chart')}?child_id={child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()[0]["sessions_grouped_by_month"]) == 3
