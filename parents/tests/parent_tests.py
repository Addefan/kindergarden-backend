from urllib.parse import urlencode

from django.urls import reverse
from faker import Faker

from core.tests import BaseTestListView, BaseTestUpdateView
from parents.serializers import ParentSerializer


class TestParentViewSet(BaseTestListView, BaseTestUpdateView):
    def test_list_parents_as_superuser(self, api_client, superuser_auth_kwargs, parent):
        self.base_test_list(api_client, superuser_auth_kwargs, reverse("parents-list"))

    def test_list_parents_as_parent(self, api_client, parent_auth_kwargs, parent):
        self.base_test_list(api_client, parent_auth_kwargs, reverse("parents-list"))

    def test_list_parents_with_filters(self, api_client, superuser_auth_kwargs, parent):
        self.base_test_list(
            api_client,
            superuser_auth_kwargs,
            reverse("parents-list") + "?" + urlencode({"first_name": parent.first_name}),
        )

    def test_update_parent(self, api_client, parent_auth_kwargs, parent):
        data = ParentSerializer(parent).data
        data["first_name"] = Faker().first_name()

        self.base_test_update(
            api_client, parent_auth_kwargs, reverse("parents-list") + f"{parent.role}/", parent, data, "first_name"
        )
