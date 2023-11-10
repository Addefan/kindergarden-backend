import pytest
from django.forms import model_to_dict
from django.urls import reverse
from core.tests import BaseTestViewSet


class TestEventViewSet(BaseTestViewSet):
    def test_list_events(self, api_client, specialist_auth_kwargs):
        self.base_test_list(api_client, specialist_auth_kwargs, reverse("events-list"))

    def test_retrieve_event(self, api_client, specialist_auth_kwargs, event):
        self.base_test_retrieve(
            api_client, specialist_auth_kwargs, reverse("events-detail", kwargs={"pk": event.id}), event, "id"
        )

    def test_create_event(self, api_client, specialist_auth_kwargs, event):
        self.base_test_create(api_client, specialist_auth_kwargs, reverse("events-list"), data=model_to_dict(event))

    def test_update_event(self, api_client, specialist_auth_kwargs, event):
        data = model_to_dict(event)
        data["title"] = "test"

        self.base_test_update(
            api_client, specialist_auth_kwargs, reverse("events-detail", kwargs={"pk": event.id}), event, data, "title"
        )

    def test_partial_update_event(self, api_client, specialist_auth_kwargs, event):
        data = {"title": "test"}

        self.base_test_partial_update(
            api_client, specialist_auth_kwargs, reverse("events-detail", kwargs={"pk": event.id}), event, data, "title"
        )

    def test_destroy_event(self, api_client, specialist_auth_kwargs, event):
        self.base_test_destroy(api_client, specialist_auth_kwargs, reverse("events-detail", kwargs={"pk": event.id}))
