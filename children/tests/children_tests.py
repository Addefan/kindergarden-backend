from django.urls import reverse

from core.tests import BaseTestViewSet


class TestChildViewSet(BaseTestViewSet):
    def test_list_children(self, api_client, auth_kwargs, child):
        self.base_test_list(api_client, auth_kwargs(child.user), reverse("children-list"))

    def test_get_child(self, api_client, auth_kwargs, child):
        self.base_test_retrieve(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
            child,
            "id",)

    def test_create_child(self, api_client, auth_kwargs, user_parent):
        data = {
            "user": user_parent.id,
            "first_name": "First name",
            "last_name": "Last name"
        }
        self.base_test_create(
            api_client, auth_kwargs(user_parent), reverse("children-list"), data
        )

    def test_update_child(self, api_client, auth_kwargs, child):
        data_update = {
            "user": child.user.id,
            "first_name": "New name",
            "last_name": "Last name"
        }

        self.base_test_update(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
            child,
            data_update,
            "first_name",
        )

    def test_partial_update_child(self, api_client, auth_kwargs, child):
        data = {"last_name": "Name Last"}
        self.base_test_partial_update(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
            child,
            data,
            "last_name",
        )

    def test_destroy_child(self, api_client, auth_kwargs, child):
        self.base_test_destroy(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
        )
