from urllib.parse import urlencode

import factory.fuzzy
import pytest
from django.urls import reverse
from faker import Faker

from core.tests import BaseTestViewSet, BaseTestFilterMixin
from parents.models import Passport
from parents.serializers import PassportSerializer
from parents.tests.factories import PassportFactory


class TestPassportViewSet(BaseTestViewSet, BaseTestFilterMixin):
    model = Passport

    def test_list_passports(self, api_client, auth_kwargs, parent):
        PassportFactory.create_batch(3)
        return self.base_test_list(api_client, auth_kwargs(parent.user), reverse("passports-list"))

    def test_list_passports_with_filters(self, api_client, auth_kwargs, parent, passport):
        passports = PassportFactory.create_batch(5)
        passport = Faker().random_element(elements=passports)
        filter_kwargs = {"parent": passport.parent_id}

        return self.base_test_filters(
            api_client,
            auth_kwargs(passport.parent.user),
            reverse("passports-list") + "?" + urlencode(filter_kwargs),
            passport,
            filter_kwargs,
        )

    def test_retrieve_passport(self, api_client, auth_kwargs, passport):
        return self.base_test_retrieve(
            api_client,
            auth_kwargs(passport.parent.user),
            reverse("passports-detail", kwargs={"pk": passport.id}),
            passport,
            "id",
        )

    def test_create_passport(self, api_client, auth_kwargs, parent):
        data = PassportSerializer(PassportFactory.build(parent=parent)).data

        return self.base_test_create(api_client, auth_kwargs(parent.user), reverse("passports-list"), data)

    def test_update_passport(self, api_client, auth_kwargs, passport):
        data = PassportSerializer(passport).data
        data["series"] = factory.fuzzy.FuzzyText(length=4).fuzz()

        return self.base_test_update(
            api_client,
            auth_kwargs(passport.parent.user),
            reverse("passports-detail", kwargs={"pk": passport.id}),
            passport,
            data,
            "series",
        )

    # TODO fix 'partial_update' action
    @pytest.mark.xfail(raises=KeyError)
    def test_partial_update_passport(self, api_client, auth_kwargs, passport):
        data = {"series": factory.fuzzy.FuzzyText(length=4).fuzz()}

        return self.base_test_partial_update(
            api_client,
            auth_kwargs(passport.parent.user),
            reverse("passports-detail", kwargs={"pk": passport.id}),
            passport,
            data,
            "series",
        )

    # TODO fix 'destroy' action
    @pytest.mark.xfail(raises=AssertionError)
    def test_destroy_passport(self, api_client, auth_kwargs, passport):
        return self.base_test_destroy(
            api_client, auth_kwargs(passport.parent.user), reverse("passports-detail", kwargs={"pk": passport.id})
        )
