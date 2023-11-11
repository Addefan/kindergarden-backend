import pytest
from django.urls import reverse

from core.tests import BaseTestListView, BaseTestPermissionsMixin
from staff.test.factories import PedagogicalCertificationFactory


class TestPedagogicalCertificationStatsView(BaseTestListView, BaseTestPermissionsMixin):
    def test_permission_denied_for_specialist(self, api_client, auth_kwargs, specialist):
        self.base_test_permission_denied(
            api_client, auth_kwargs(specialist.user), reverse("pedagogical_certification_stats")
        )

    def test_list_pedagogical_certification_stats(self, api_client, auth_kwargs, specialist, superuser):
        PedagogicalCertificationFactory.create_batch(3, specialist=specialist)
        self.base_test_list(api_client, auth_kwargs(superuser), reverse("pedagogical_certification_stats"))
