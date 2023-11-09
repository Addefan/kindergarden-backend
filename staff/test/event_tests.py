import pytest
from django.forms import model_to_dict
from django.urls import reverse
from rest_framework import status


class TestEvent:
    def test_list_events(self, api_client, auth_kwargs):
        response = api_client.get(reverse("events-list"), **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) > 0

    def test_retrieve_event(self, api_client, auth_kwargs, event):
        response = api_client.get(reverse("events-detail", kwargs={"pk": event.id}), **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == event.id

    def test_post_event(self, api_client, auth_kwargs, event):
        response = api_client.post(reverse("events-list"), data=model_to_dict(event), **auth_kwargs)

        assert response.status_code == status.HTTP_201_CREATED, response.content

    def test_update_event(self, api_client, auth_kwargs, event):
        data = model_to_dict(event)
        data["title"] = "test"
        response = api_client.put(reverse("events-detail", kwargs={"pk": event.id}), data=data, **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        event.refresh_from_db()
        assert event.title == "test"

    def test_partial_update_event(self, api_client, auth_kwargs, event):
        data = {"title": "test"}
        response = api_client.patch(reverse("events-detail", kwargs={"pk": event.id}), data=data, **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        event.refresh_from_db()
        assert event.title == "test"

    def test_destroy_event(self, api_client, auth_kwargs, event):
        response = api_client.delete(reverse("events-detail", kwargs={"pk": event.id}), **auth_kwargs)

        assert response.status_code == status.HTTP_204_NO_CONTENT
