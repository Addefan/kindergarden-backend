from datetime import timedelta, datetime

import pytest
from django.urls import reverse
from rest_framework import status

from children.enums import ApplicationStatus
from children.models import Application
from children.tests.factories import ApplicationFactory
from core.tests import BaseTestViewSet, BaseTestFilterMixin
from factories import UserParentFactory


class TestApplicationViewSet(BaseTestViewSet, BaseTestFilterMixin):
    model = Application

    data_to_create = {
        "is_adapted_study": True,
        "is_special_environ": True,
        "start_study_at": datetime.today().strftime("%Y-%m-%d"),
    }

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
        self.data_to_create["child"] = child.id
        self.base_test_create(api_client, auth_kwargs(child.user), reverse("application-list"), self.data_to_create)

    @staticmethod
    def base_create_application_error(api_client, auth_kwargs, data):
        response = api_client.post(reverse("application-list"), **auth_kwargs, data=data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_application_failed_for_unfamiliar_child(self, api_client, auth_kwargs, child):
        self.data_to_create["child"] = child.id
        user_parent = UserParentFactory()

        self.base_create_application_error(api_client, auth_kwargs(user_parent), self.data_to_create)

    def test_create_only_one_application_for_child(self, api_client, auth_kwargs):
        application = ApplicationFactory(status=ApplicationStatus.ON_APPROVAL)
        self.data_to_create["child"] = application.child.id

        self.base_create_application_error(api_client, auth_kwargs(application.child.user), self.data_to_create)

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
