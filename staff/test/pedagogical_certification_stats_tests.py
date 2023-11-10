import pytest
from django.urls import reverse

from core.tests import BaseTestListView


class TestPedagogicalCertificationStatsView(BaseTestListView):
    def test_list_pedagogical_certification_stats(self, api_client, superuser_auth_kwargs, pedagogical_certification):
        self.base_test_list(api_client, superuser_auth_kwargs, reverse("pedagogical_certification_stats"))
