import pytest
from django.urls import reverse
from faker import Faker

from core.tests import BaseTestViewSet, BaseTestPermissionsMixin
from staff.serializers import EventSerializer
from staff.test.factories import EventFactory


class TestEventViewSet(BaseTestViewSet, BaseTestPermissionsMixin):
    def test_permission_denied_for_parents(self, api_client, auth_kwargs, parent):
        self.base_test_permission_denied(api_client, auth_kwargs(parent.user), reverse("events-list"))

    def test_list_events(self, api_client, auth_kwargs, specialist):
        EventFactory.create_batch(3)
        self.base_test_list(api_client, auth_kwargs(specialist.user), reverse("events-list"))

    def test_retrieve_event(self, api_client, auth_kwargs, specialist, event):
        self.base_test_retrieve(
            api_client, auth_kwargs(specialist.user), reverse("events-detail", kwargs={"pk": event.id}), event, "id"
        )

    def test_create_event(self, api_client, auth_kwargs, specialist):
        data = EventSerializer(EventFactory.build(specialist=specialist)).data

        self.base_test_create(api_client, auth_kwargs(specialist.user), reverse("events-list"), data)

    def test_update_event(self, api_client, auth_kwargs, specialist, event):
        data = EventSerializer(event).data
        data["title"] = Faker().word()

        self.base_test_update(
            api_client,
            auth_kwargs(specialist.user),
            reverse("events-detail", kwargs={"pk": event.id}),
            event,
            data,
            "title",
        )

    def test_partial_update_event(self, api_client, auth_kwargs, specialist, event):
        data = {"title": Faker().word()}

        self.base_test_partial_update(
            api_client,
            auth_kwargs(specialist.user),
            reverse("events-detail", kwargs={"pk": event.id}),
            event,
            data,
            "title",
        )

    def test_destroy_event(self, api_client, auth_kwargs, specialist, event):
        self.base_test_destroy(
            api_client, auth_kwargs(specialist.user), reverse("events-detail", kwargs={"pk": event.id})
        )
