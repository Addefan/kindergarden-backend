from typing import Any
from urllib.parse import urlencode

from django.urls import reverse
from faker import Faker
from rest_framework import status

from core.tests import BaseTestListView, BaseTestUpdateView, BaseTestFilterMixin
from factories import ParentFactory
from parents.models import Parent
from parents.serializers import ParentSerializer


class TestParentViewSet(BaseTestListView, BaseTestUpdateView, BaseTestFilterMixin):
    model = Parent

    def test_list_parents_as_superuser(self, api_client, auth_kwargs, superuser):
        ParentFactory.create_batch(3)
        self.base_test_list(api_client, auth_kwargs(superuser), reverse("parents-list"))

    def test_list_parents_as_parent(self, api_client, auth_kwargs, superuser, user_parent):
        ParentFactory.create_batch(3, user=user_parent)
        self.base_test_list(api_client, auth_kwargs(user_parent), reverse("parents-list"))

    def test_list_parents_with_filters(self, api_client, auth_kwargs, superuser):
        parents = ParentFactory.create_batch(3)
        parent = Faker().random_element(elements=parents)
        filter_kwargs = {"first_name": parent.first_name}
        self.base_test_filters(
            api_client,
            auth_kwargs(superuser),
            reverse("parents-list") + "?" + urlencode(filter_kwargs),
            parent,
            filter_kwargs,
        )

    def test_update_parent(self, api_client, auth_kwargs, parent):
        data = ParentSerializer(parent).data
        data["first_name"] = Faker().first_name()

        self.base_test_update(
            api_client,
            auth_kwargs(parent.user),
            reverse("parents-list") + f"{parent.role}/",
            parent,
            data,
            "first_name",
        )


def test_parent_role_update(api_client, auth_kwargs, parent):
    response = api_client.put(reverse("parents-put", args=("incorrect_role",)), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_non_existing_parent_update(api_client, auth_kwargs, user_parent):
    data: dict[str, Any] = {"is_confired": True}
    response = api_client.put(reverse("parents-put", args=(Parent.Role.FATHER,)), data=data, **auth_kwargs(user_parent))

    assert response.status_code == status.HTTP_200_OK


def test_parent_get_as_parent(api_client, auth_kwargs):
    parent: Parent = ParentFactory.create()
    response = api_client.get(reverse("parents-list"), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("count") == 2
