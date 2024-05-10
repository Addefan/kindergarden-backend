from django.urls import reverse
from rest_framework import status

from kindergarten.models import IndividualVisit


def test_specialist_retrieve_group_visit(api_client, auth_kwargs, individual_visit, specialist):
    response_200 = api_client.get(
        reverse("individual-visits-detail", args=(individual_visit.id,)),
        **auth_kwargs(individual_visit.course_event.course.specialist.user)
    )
    response_404 = api_client.put(
        reverse("individual-visits-detail", args=(individual_visit.id,)), **auth_kwargs(specialist.user)
    )

    assert response_200.status_code == status.HTTP_200_OK
    assert response_404.status_code == status.HTTP_404_NOT_FOUND


def test_parent_individual_visit_retrieve(api_client, auth_kwargs, individual_visit, parent):
    response_200 = api_client.get(
        reverse("individual-visits-detail", args=(individual_visit.id,)), **auth_kwargs(individual_visit.child.user)
    )
    response_404 = api_client.put(
        reverse("individual-visits-detail", args=(individual_visit.id,)), **auth_kwargs(parent.user)
    )

    assert response_200.status_code == status.HTTP_200_OK
    assert response_404.status_code == status.HTTP_403_FORBIDDEN


def test_superuser_individual_visit_retrieve(api_client, auth_kwargs, individual_visit, superuser):
    response_200 = api_client.get(
        reverse("individual-visits-detail", args=(individual_visit.id,)), **auth_kwargs(superuser)
    )

    assert response_200.status_code == status.HTTP_200_OK


def test_create_individual_visit(api_client, auth_kwargs, specialist, child, course_event):
    course_event.course.attenders.add(child)
    data = {
        "child": child.id,
        "course_event": course_event.id,
        "status": "",
    }
    response1 = api_client.post(reverse("individual-visits-list"), data=data, **auth_kwargs(specialist.user))
    response2 = api_client.post(
        reverse("individual-visits-list"), data=data | {"status": "Н"}, **auth_kwargs(specialist.user)
    )

    assert response1.status_code == status.HTTP_200_OK
    assert response1.json() == {}

    assert response2.status_code == status.HTTP_201_CREATED
    assert response2.json().get("child") == child.id


def test_update_individual_visit(api_client, auth_kwargs, individual_visit, course_event):
    data = {
        "child": individual_visit.child.id,
        "course_event": individual_visit.course_event.id,
        "status": "Н",
    }

    response = api_client.put(
        reverse("individual-visits-detail", args=(individual_visit.id,)),
        data=data,
        **auth_kwargs(individual_visit.course_event.course.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert IndividualVisit.objects.count() == 1


def test_partial_update_individual_visit(api_client, auth_kwargs, individual_visit, course_event):
    data = {
        "child": individual_visit.child.id,
        "course_event": individual_visit.course_event.id,
        "status": "П",
    }

    response = api_client.patch(
        reverse("individual-visits-detail", args=(individual_visit.id,)),
        data=data,
        **auth_kwargs(individual_visit.course_event.course.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("status") == "П"


def test_count_individual_visit(api_client, auth_kwargs, individual_visit, superuser):
    response = api_client.get(reverse("individual-visits-count"), **auth_kwargs(superuser))

    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("total") == 1
