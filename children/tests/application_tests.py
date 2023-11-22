from datetime import timedelta, datetime

import pytest
from django.urls import reverse

from core.tests import BaseTestViewSet


class TestApplicationViewSet(BaseTestViewSet):
    def test_list_applications(self, api_client, auth_kwargs, application):
        self.base_test_list(api_client, auth_kwargs(application.child.user), reverse("application-list"))

    def test_get_application(self, api_client, auth_kwargs, application):
        self.base_test_retrieve(
            api_client,
            auth_kwargs(application.child.user),
            reverse("application-detail", kwargs={"pk": application.id}),
            application,
            "id",)

    def test_create_application(self, api_client, auth_kwargs, child):
        data = {
            "child": child.id,
            "is_adapted_study": True,
            "is_special_environ": True,
            "start_study_at": datetime.today().strftime("%Y-%m-%d"),
        }
        self.base_test_create(
            api_client, auth_kwargs(child.user), reverse("application-list"), data
        )

    @pytest.mark.xfail(reason="There is no functionality to update application")
    def test_update_application(self, api_client, auth_kwargs, application):
        new_date = datetime.strptime(application.start_study_at, "%Y-%m-%d") + timedelta(days=1)
        data_update = {
            "child": application.child.id,
            "is_adapted_study": application.is_adapted_study,
            "is_special_environ": application.is_special_environ,
            "start_study_at": new_date.strftime("%Y-%m-%d"),
        }

        self.base_test_update(
            api_client,
            auth_kwargs(application.child.user),
            reverse("application-detail", kwargs={"pk": application.id}),
            application,
            data_update,
            "start_study_at",
        )

    @pytest.mark.xfail(reises=KeyError, reason="Error in serializer validation")
    def test_partial_update_application(self, api_client, auth_kwargs, application):
        new_date = datetime.strptime(application.start_study_at, "%Y-%m-%d") + timedelta(days=1)
        data = {"start_study_at": new_date.strftime("%Y-%m-%d")}
        self.base_test_partial_update(
            api_client,
            auth_kwargs(application.child.user),
            reverse("application-detail", kwargs={"pk": application.id}),
            application,
            data,
            "start_study_at",
        )

    def test_destroy_application(self, api_client, auth_kwargs, application):
        self.base_test_destroy(
            api_client,
            auth_kwargs(application.child.user),
            reverse("application-detail", kwargs={"pk": application.id}),
        )
