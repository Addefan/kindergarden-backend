from datetime import timedelta

from django.urls import reverse
from rest_framework import status

from factories import ParentFactory
from kindergarten.models import GroupVisit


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
        **auth_kwargs(group_visit_with_specialist.child.group.specialists.all()[0].user)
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
        **auth_kwargs(group_visit_with_specialist.child.group.specialists.all()[0].user)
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
