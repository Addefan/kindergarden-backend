import datetime
from datetime import timedelta

from django.urls import reverse
from django.utils.http import urlencode
from rest_framework import status

from core.tests import BaseTestViewSet, BaseTestRetrieveView, BaseTestPermissionsMixin
from factories import ParentFactory
from kindergarten.models import GroupVisit
from kindergarten.tests.factories import GroupVisitFactory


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


class TestGroupAttendanceAggregatedByDateViewSet(BaseTestPermissionsMixin):
    def test_list_as_superuser(self, api_client, auth_kwargs, superuser):
        batch_size = 5
        now = datetime.datetime.now().date()
        GroupVisitFactory.create_batch(batch_size, date=now)
        link = f"{reverse('attendance-list')}?{urlencode({'date': now.strftime('%Y-%m-%d')})}"
        response = api_client.get(link, **auth_kwargs(superuser))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["total"] == batch_size

    def test_list_as_supervisor(self, api_client, auth_kwargs, supervisor):
        batch_size = 5
        now = datetime.datetime.now().date()
        GroupVisitFactory.create_batch(batch_size, date=now)
        link = f"{reverse('attendance-list')}?{urlencode({'date': now.strftime('%Y-%m-%d')})}"
        response = api_client.get(link, **auth_kwargs(supervisor))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["total"] == batch_size

    def test_permission_denied_for_specialist(self, api_client, auth_kwargs, specialist):
        self.base_test_permission_denied(api_client, auth_kwargs(specialist.user), reverse("attendance-list"))
