from django.urls import reverse
from faker import Faker

from core.tests import BaseTestViewSet, BaseTestPermissionsMixin
from staff.serializers import PedagogicalCertificationSerializer
from staff.tests.factories import PedagogicalCertificationFactory


class TestPedagogicalCertificationViewSet(BaseTestViewSet, BaseTestPermissionsMixin):
    def test_permission_denied_for_parents(self, api_client, auth_kwargs, parent):
        self.base_test_permission_denied(
            api_client, auth_kwargs(parent.user), reverse("pedagogical_certifications-list")
        )

    def test_list_pedagogical_certifications(self, api_client, auth_kwargs, specialist):
        PedagogicalCertificationFactory.create_batch(3, specialist=specialist)
        self.base_test_list(api_client, auth_kwargs(specialist.user), reverse("pedagogical_certifications-list"))

    def test_retrieve_pedagogical_certifications(self, api_client, auth_kwargs, specialist, pedagogical_certification):
        self.base_test_retrieve(
            api_client,
            auth_kwargs(specialist.user),
            reverse("pedagogical_certifications-detail", kwargs={"pk": pedagogical_certification.id}),
            pedagogical_certification,
            "id",
        )

    def test_create_pedagogical_certification(self, api_client, specialist, auth_kwargs):
        data = PedagogicalCertificationSerializer(PedagogicalCertificationFactory.build(specialist=specialist)).data

        self.base_test_create(
            api_client, auth_kwargs(specialist.user), reverse("pedagogical_certifications-list"), data
        )

    def test_update_pedagogical_certification(self, api_client, auth_kwargs, specialist, pedagogical_certification):
        data = PedagogicalCertificationSerializer(pedagogical_certification).data
        data["year"] = int(Faker().year())

        self.base_test_update(
            api_client,
            auth_kwargs(specialist.user),
            reverse("pedagogical_certifications-detail", kwargs={"pk": pedagogical_certification.id}),
            pedagogical_certification,
            data,
            "year",
        )

    def test_partial_update_pedagogical_certification(
        self, api_client, auth_kwargs, specialist, pedagogical_certification
    ):
        data = {"year": int(Faker().year())}
        self.base_test_partial_update(
            api_client,
            auth_kwargs(specialist.user),
            reverse("pedagogical_certifications-detail", kwargs={"pk": pedagogical_certification.id}),
            pedagogical_certification,
            data,
            "year",
        )

    def test_destroy_pedagogical_certification(self, api_client, auth_kwargs, specialist, pedagogical_certification):
        self.base_test_destroy(
            api_client,
            auth_kwargs(specialist.user),
            reverse("pedagogical_certifications-detail", kwargs={"pk": pedagogical_certification.id}),
        )
