import pytest
from django.urls import reverse

from core.tests import BaseTestListView
from staff.test.factories import PedagogicalCertificationFactory


class TestPedagogicalCertificationStatsView(BaseTestListView):
    def test_list_pedagogical_certification_stats(self, superuser_api_client, auth_kwargs):
        PedagogicalCertificationFactory.create_batch(2)
        self.base_test_list(superuser_api_client, auth_kwargs, reverse("pedagogical_certification_stats"))
