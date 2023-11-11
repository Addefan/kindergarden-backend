import pytest
from django.urls import reverse

from core.tests import BaseTestListView, BaseTestPermissionsMixin


class TestPedagogicalCertificationStatsView(BaseTestListView, BaseTestPermissionsMixin):
    def test_permission_denied_for_specialist(self, api_client, specialist_auth_kwargs):
        self.base_test_permission_denied(api_client, specialist_auth_kwargs, reverse("pedagogical_certification_stats"))

    def test_list_pedagogical_certification_stats(self, api_client, superuser_auth_kwargs, pedagogical_certification):
        self.base_test_list(api_client, superuser_auth_kwargs, reverse("pedagogical_certification_stats"))
