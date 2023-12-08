from django.urls import reverse
from rest_framework import status


def test_get_questions(api_client, auth_kwargs, specialist, question):
    response = api_client.get(reverse("question-list", args=(question.test.id,)), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_create_question(api_client, auth_kwargs, specialist, test):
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


def test_get_question(api_client, auth_kwargs, specialist, question):
    url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == question.id


def test_update_question(api_client, auth_kwargs, specialist, question):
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


def test_partial_update_question(api_client, auth_kwargs, specialist, question):
    data_patch = {"name": "partial_update"}
    url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
    response = api_client.patch(url, data=data_patch, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    question.refresh_from_db()
    assert question.name == "partial_update"


def test_destroy_question(api_client, auth_kwargs, specialist, question):
    url = reverse("question-detail", kwargs={"test_id": question.test.id, "pk": question.id})
    response = api_client.delete(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_204_NO_CONTENT
