from urllib.parse import urlencode

import pytest
from django.urls import reverse
import factory.fuzzy

from core.tests import BaseTestViewSet
from parents.serializers import PassportSerializer
from parents.tests.factories import PassportFactory


class TestPassportViewSet(BaseTestViewSet):
    # TODO create_batch to generate multiple test instances
    def test_list_passports(self, api_client, parent_auth_kwargs, passport):
        return self.base_test_list(api_client, parent_auth_kwargs, reverse("passports-list"))

    def test_list_passports_with_filters(self, api_client, parent_auth_kwargs, passport):
        return self.base_test_list(
            api_client, parent_auth_kwargs, reverse("passports-list") + "?" + urlencode({"parent": passport.parent_id})
        )

    def test_retrieve_passport(self, api_client, parent_auth_kwargs, passport):
        return self.base_test_retrieve(
            api_client, parent_auth_kwargs, reverse("passports-detail", kwargs={"pk": passport.id}), passport, "id"
        )

    def test_create_passport(self, api_client, parent_auth_kwargs, parent):
        data = PassportSerializer(PassportFactory.build(parent=parent)).data

        return self.base_test_create(api_client, parent_auth_kwargs, reverse("passports-list"), data)

    def test_update_passport(self, api_client, parent_auth_kwargs, passport):
        data = PassportSerializer(passport).data
        data["series"] = factory.fuzzy.FuzzyText(length=4).fuzz()

        return self.base_test_update(
            api_client,
            parent_auth_kwargs,
            reverse("passports-detail", kwargs={"pk": passport.id}),
            passport,
            data,
            "series",
        )

    # TODO fix 'partial_update' action
    # def test_partial_update_passport(self, api_client, parent_auth_kwargs, passport):
    #     data = {"series": factory.fuzzy.FuzzyText(length=4).fuzz()}
    #
    #     return self.base_test_partial_update(api_client, parent_auth_kwargs, reverse("passports-detail", kwargs={
    #         "pk": passport.id
    #     }), passport, data, "series")

    # TODO fix 'destroy' action
    # def test_destroy_passport(self, api_client, parent_auth_kwargs, passport):
    #     return self.base_test_destroy(api_client, parent_auth_kwargs, reverse("passports-detail", kwargs={
    #         "pk": passport.id
    #     }))
