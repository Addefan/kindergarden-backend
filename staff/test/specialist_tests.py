from faker import Faker
import pytest
from django.urls import reverse

from core.tests import BaseTestListView, BaseTestRetrieveView, BaseTestUpdateView, BaseTestPermissionsMixin
from factories import SpecialistFactory
from staff.serializers import SpecialistSerializer


class TestSpecialistViewSet(BaseTestListView, BaseTestRetrieveView, BaseTestUpdateView, BaseTestPermissionsMixin):
    def test_permission_denied_for_specialist(self, api_client, auth_kwargs, specialist):
        self.base_test_permission_denied(api_client, auth_kwargs(specialist.user), reverse("specialists-list"))

    def test_list_specialists(self, api_client, superuser, auth_kwargs):
        SpecialistFactory.create_batch(3)
        self.base_test_list(api_client, auth_kwargs(superuser), reverse("specialists-list"))

    def test_retrieve_specialist(self, api_client, auth_kwargs, superuser, specialist):
        self.base_test_retrieve(
            api_client,
            auth_kwargs(superuser),
            reverse("specialists-detail", kwargs={"pk": specialist.id}),
            specialist,
            "id",
        )

    def test_update_specialist(self, api_client, auth_kwargs, superuser, specialist):
        data = SpecialistSerializer(specialist).data
        data["university_degree"] = Faker().job()

        self.base_test_update(
            api_client,
            auth_kwargs(superuser),
            reverse("specialists-detail", kwargs={"pk": specialist.id}),
            specialist,
            data,
            "university_degree",
        )
