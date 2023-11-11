from faker import Faker
import pytest
from django.urls import reverse

from core.tests import BaseTestListView, BaseTestRetrieveView, BaseTestUpdateView, BaseTestPermissionsMixin
from staff.serializers import SpecialistSerializer


class TestSpecialistViewSet(BaseTestListView, BaseTestRetrieveView, BaseTestUpdateView, BaseTestPermissionsMixin):
    def test_permission_denied_for_specialist(self, api_client, specialist_auth_kwargs):
        self.base_test_permission_denied(api_client, specialist_auth_kwargs, reverse("specialists-list"))

    def test_list_specialists(self, api_client, superuser_auth_kwargs, specialist):
        self.base_test_list(api_client, superuser_auth_kwargs, reverse("specialists-list"))

    def test_retrieve_specialist(self, api_client, superuser_auth_kwargs, specialist):
        self.base_test_retrieve(
            api_client,
            superuser_auth_kwargs,
            reverse("specialists-detail", kwargs={"pk": specialist.id}),
            specialist,
            "id",
        )

    def test_update_specialist(self, api_client, superuser_auth_kwargs, specialist, user_for_specialist_creation):
        data = SpecialistSerializer(specialist).data
        data["university_degree"] = Faker().job()

        self.base_test_update(
            api_client,
            superuser_auth_kwargs,
            reverse("specialists-detail", kwargs={"pk": specialist.id}),
            specialist,
            data,
            "university_degree",
        )
