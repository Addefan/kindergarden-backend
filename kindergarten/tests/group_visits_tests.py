import datetime
from datetime import timedelta
from typing import MutableMapping, Any
from dateutil.relativedelta import relativedelta

from django.urls import reverse
from django.utils.http import urlencode
from rest_framework import status

from core.tests import BaseTestPermissionsMixin
from factories import ParentFactory, ChildFactory
from kindergarten.choices import StatusChoices
from kindergarten.models import GroupVisit
from kindergarten.tests.factories import GroupVisitFactory
from management.tests.factories import HolidayFactory


def test_create_group_visit(api_client, auth_kwargs, specialist, child):
    data_post = {
        "child": child.id,
        "date": child.group.created_at,
        "status": "Н",
    }
    response = api_client.post(reverse("group-visits-list"), data=data_post, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_201_CREATED
    assert GroupVisit.objects.count() == 1


def test_no_create_group_visit_with_invalid_date(api_client, auth_kwargs, specialist, child):
    data_post = {
        "child": child.id,
        "date": child.group.created_at - timedelta(days=1),
        "status": "Н",
    }
    response = api_client.post(reverse("group-visits-list"), data=data_post, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert GroupVisit.objects.count() == 0


def test_delete_group_visit(api_client, auth_kwargs, specialist, group_visit):
    data_post = {
        "child": group_visit.child.id,
        "date": group_visit.date,
        "status": "",
    }
    response = api_client.post(reverse("group-visits-list"), data=data_post, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert GroupVisit.objects.count() == 0


def test_update_group_visit_reason(api_client, auth_kwargs, specialist, group_visit_with_specialist):
    data_put = {
        "child": group_visit_with_specialist.child.id,
        "date": group_visit_with_specialist.date,
        "status": group_visit_with_specialist.status,
        "reasons": "по болезни",
    }
    response = api_client.put(
        reverse("group-visits-detail", args=(group_visit_with_specialist.id,)),
        data=data_put,
        **auth_kwargs(group_visit_with_specialist.child.group.specialists.all()[0].user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["reasons"] == "по болезни"


def test_partial_update_group_visit_reason(api_client, auth_kwargs, group_visit_with_specialist):
    data_patch = {
        "reasons": "по болезни",
    }
    response = api_client.patch(
        reverse("group-visits-detail", args=(group_visit_with_specialist.id,)),
        data=data_patch,
        **auth_kwargs(group_visit_with_specialist.child.group.specialists.all()[0].user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["reasons"] == "по болезни"


def test_parent_has_access_for_only_own_child(api_client, auth_kwargs, specialist, group_visit):
    response = api_client.get(
        reverse("group-visits-detail", args=(group_visit.id,)), **auth_kwargs(group_visit.child.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert int(response.json()["child"]) == group_visit.child.id


def test__parent_has_no_access_for_other_child(api_client, auth_kwargs, specialist, group_visit):
    parent = ParentFactory()
    response = api_client.get(reverse("group-visits-detail", args=(group_visit.id,)), **auth_kwargs(parent.user))

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_list_group_visits(api_client, auth_kwargs, group_visit, specialist):
    response = api_client.get(reverse("group-visits-list"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_holidays_list(api_client, auth_kwargs, specialist):
    HolidayFactory.create_batch(5)
    response = api_client.get(reverse("group-visits-holidays"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 5


def test_group_visits_count(api_client, auth_kwargs, specialist):
    GroupVisitFactory.create_batch(5)
    response = api_client.get(reverse("group-visits-count"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("total") == 5


class TestGroupAttendanceAggregatedByDateViewSet(BaseTestPermissionsMixin):
    @staticmethod
    def get_url(path: str, query_params: MutableMapping):
        return f"{path}?{urlencode(query_params)}"

    def base_test_list_group_attendance(self, api_client, auth_kwargs, role):
        batch_size = 5
        now = datetime.datetime.now().date()
        GroupVisitFactory.create_batch(batch_size, date=now)
        url = self.get_url(reverse("attendance-list"), {"date": now.strftime("%Y-%m-%d")})
        response = api_client.get(url, **auth_kwargs(role))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["total"] == batch_size

    def test_list_group_attendance_as_superuser(self, api_client, auth_kwargs, superuser):
        self.base_test_list_group_attendance(api_client, auth_kwargs, superuser)

    def test_list_group_attendance_as_supervisor(self, api_client, auth_kwargs, supervisor):
        self.base_test_list_group_attendance(api_client, auth_kwargs, supervisor)

    def test_permission_denied_for_specialist(self, api_client, auth_kwargs, specialist):
        self.base_test_permission_denied(api_client, auth_kwargs(specialist.user), reverse("attendance-list"))

    def test_invalid_query_params(self, api_client, auth_kwargs, superuser):
        now = datetime.datetime.now().date()
        url = self.get_url(reverse("attendance-list"), {"date": now.strftime("%y-%m-%d")})
        response = api_client.get(url, **auth_kwargs(superuser))

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_not_found(self, api_client, auth_kwargs, superuser):
        batch_size = 5
        now = datetime.datetime.now().date()
        GroupVisitFactory.create_batch(batch_size, date=now)
        url = self.get_url(
            reverse("attendance-list"), {"date": (datetime.datetime.now() + timedelta(1)).date().strftime("%Y-%m-%d")}
        )
        response = api_client.get(url, **auth_kwargs(superuser))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["total"] == 0

    def test_retrieve_group_attendance(self, api_client, auth_kwargs, group, superuser):
        attended_count = 3
        not_attended_count = 2
        batch_size = attended_count + not_attended_count
        now = datetime.datetime.now().date()
        children = ChildFactory.create_batch(batch_size, group=group)

        for i, child in enumerate(children, start=1):
            attendance_status = StatusChoices.attended if i <= attended_count else StatusChoices.absent
            GroupVisitFactory.create(child=child, date=now, status=attendance_status)

        url = self.get_url(reverse("attendance-detail", kwargs={"group": group.id}), {"date": now.strftime("%Y-%m-%d")})
        response = api_client.get(url, **auth_kwargs(superuser))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["total"] == batch_size
        assert response.json()["name"] == group.name
        assert response.json()["attended"]["count"] == attended_count
        assert response.json()["not_attended"]["count"] == not_attended_count


class TestGroupVisitPerMonthsView(BaseTestPermissionsMixin):
    """
    Tests for DashboardView
    """

    def test_permission_denied_for_specialist(self, api_client, auth_kwargs, specialist):
        self.base_test_permission_denied(
            api_client, auth_kwargs(specialist.user), url=reverse("group_visit_analytics_in_months")
        )

    def test_group_visits_forming(self, api_client, auth_kwargs, supervisor):
        today = datetime.datetime.now().date()
        GroupVisitFactory.create(date=today, status=StatusChoices.attended)

        response = api_client.get(reverse("group_visit_analytics_in_months"), **auth_kwargs(supervisor))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["visits"][0]["current"] == 1

    def test_group_truancies_forming(self, api_client, auth_kwargs, supervisor):
        today = datetime.datetime.now().date()
        HolidayFactory.create(date=today - relativedelta(days=1))
        GroupVisitFactory.create(date=today, status=StatusChoices.attended)

        response = api_client.get(reverse("group_visit_analytics_in_months"), **auth_kwargs(supervisor))

        deducting: int = 1 if today.day == 1 else 2
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["truancies"][0]["current"] == today.day - deducting
