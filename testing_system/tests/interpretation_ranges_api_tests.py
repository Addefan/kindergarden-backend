from django.urls import reverse
from rest_framework import status


def test_get_interpretation_ranges(api_client, auth_kwargs, specialist, interpretation_range):
    response = api_client.get(
        reverse("range-list", args=(interpretation_range.test.id,)), **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_create_interpretation_range(api_client, auth_kwargs, specialist, test):
    data_post = {"test": test.id, "interpretation_text": "interpretation text", "score_from": 0, "score_to": 5}
    response = api_client.post(reverse("range-list", args=(test.id,)), data=data_post, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_201_CREATED, response.content


def test_get_interpretation_range(api_client, auth_kwargs, specialist, interpretation_range):
    url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == interpretation_range.id


def test_update_interpretation_range(api_client, auth_kwargs, specialist, interpretation_range):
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


def test_partial_update_interpretation_range(api_client, auth_kwargs, specialist, interpretation_range):
    data_patch = {"interpretation_text": "partial_update"}
    url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
    response = api_client.patch(url, data=data_patch, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    interpretation_range.refresh_from_db()
    assert interpretation_range.interpretation_text == "partial_update"


def test_destroy_interpretation_range(api_client, auth_kwargs, specialist, interpretation_range):
    url = reverse("range-detail", kwargs={"test_id": interpretation_range.test.id, "pk": interpretation_range.id})
    response = api_client.delete(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_204_NO_CONTENT
