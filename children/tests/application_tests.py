from datetime import timedelta, datetime

import pytest
from django.urls import reverse

from children.models import Application
from core.tests import BaseTestViewSet, BaseTestFilterMixin


class TestApplicationViewSet(BaseTestViewSet, BaseTestFilterMixin):
    model = Application

    def test_list_applications(self, api_client, auth_kwargs, application):
        self.base_test_list(api_client, auth_kwargs(application.child.user), reverse("application-list"))

    def test_get_application(self, api_client, auth_kwargs, application):
        self.base_test_retrieve(
            api_client,
            auth_kwargs(application.child.user),
            reverse("application-detail", kwargs={"pk": application.id}),
            application,
            "id",
        )

    def test_create_application(self, api_client, auth_kwargs, child):
        data = {
            "child": child.id,
            "is_adapted_study": True,
            "is_special_environ": True,
            "start_study_at": datetime.today().strftime("%Y-%m-%d"),
        }
        self.base_test_create(api_client, auth_kwargs(child.user), reverse("application-list"), data)

    @pytest.mark.xfail(reason="Error in serializer validation when application status is on_approval")
    def test_update_application(self, api_client, auth_kwargs, application):
        data_update = {
            "child": application.child.id,
            "is_adapted_study": application.is_adapted_study,
            "is_special_environ": application.is_special_environ is False,
            "start_study_at": application.start_study_at,
        }
        self.base_test_update(
            api_client,
            auth_kwargs(application.child.user),
            reverse("application-detail", kwargs={"pk": application.id}),
            application,
            data_update,
            "is_special_environ",
        )

    @pytest.mark.xfail(raises=KeyError, reason="Error in serializer validation")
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

    def test_get_application_with_child_in_query_params(self, api_client, auth_kwargs, application):
        self.base_test_filters(
            api_client,
            auth_kwargs(application.child.user),
            f"{reverse('application-list')}?child_id={application.child.id}",
            application,
            filter_kwargs={"child": application.child.id},
        )
