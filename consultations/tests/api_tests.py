from django.urls import reverse
from django.test import override_settings
from rest_framework import status


def test_date_grouped_appointments_get(api_client, specialist, auth_kwargs, consultation, primary_diagnostic):
    response = api_client.get(reverse("appointments"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_consultation_available_times_get(api_client, specialist):
    response = api_client.get(reverse("consultation_available_times"))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


@override_settings(CELERY_TASK_ALWAYS_EAGER=True, EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend")
def test_consultation_create(api_client, specialist):
    response = api_client.get(reverse("consultation_available_times"))
    specialist_data = response.json()[0]
    data: dict[str, str | int] = {
        "full_name": "Name Surname",
        "phone_number": "+79999999999",
        "email": "example@example.com",
        "child_age": 3,
        "specialist": specialist_data.get("id"),
        "start_time": specialist_data.get("available_times")[0].get("timeslots")[0].get("start"),
        "end_time": specialist_data.get("available_times")[0].get("timeslots")[0].get("end"),
    }
    response = api_client.post(reverse("consultations-list"), data=data)

    assert response.status_code == status.HTTP_201_CREATED, response.content


def test_consultation_get(api_client, consultation):
    response = api_client.get(reverse("consultations-detail", args=(consultation.id,)))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == consultation.id


def test_consultation_update(api_client, consultation):
    data: dict[str, str | int] = {
        "full_name": consultation.full_name,
        "email": consultation.email,
        "phone_number": "+79999999999",
        "child_age": consultation.child_age,
        "reason": "new reason",
    }
    response = api_client.put(reverse("consultations-detail", args=(consultation.id,)), data=data)

    assert response.status_code == status.HTTP_200_OK
    consultation.refresh_from_db()
    assert consultation.reason == "new reason"


def test_consultations_get(api_client, specialist, consultation):
    response = api_client.get(reverse("consultations-list"))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_primary_diagnostic_available_times_get(api_client, specialist, auth_kwargs):
    response = api_client.get(
        reverse("diagnostic_available_times", args=(specialist.id,)), **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_primary_diagnostic_create(api_client, specialist):
    data: dict[str, str | int] = {
        "full_name": "Name Surname",
        "phone_number": "+79999999999",
        "email": "example@example.com",
        "child_age": 3,
    }
    response = api_client.post(reverse("primary_diagnostics-list"), data=data)

    assert response.status_code == status.HTTP_201_CREATED, response.content


def test_primary_diagnostic_get(api_client, primary_diagnostic):
    response = api_client.get(reverse("primary_diagnostics-detail", args=(primary_diagnostic.id,)))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == primary_diagnostic.id


def test_primary_diagnostic_update(api_client, primary_diagnostic, specialist, auth_kwargs):
    response = api_client.get(
        reverse("diagnostic_available_times", args=(specialist.id,)), **auth_kwargs(specialist.user)
    )
    specialist_data = response.json()
    data: dict[str, str | int] = {
        "full_name": primary_diagnostic.full_name,
        "email": primary_diagnostic.email,
        "phone_number": "+79999999999",
        "child_age": primary_diagnostic.child_age,
        "start_time": specialist_data.get("available_times")[0].get("timeslots")[0].get("start"),
        "end_time": specialist_data.get("available_times")[0].get("timeslots")[0].get("end"),
    }
    response = api_client.put(reverse("primary_diagnostics-detail", args=(primary_diagnostic.id,)), data=data)

    assert response.status_code == status.HTTP_200_OK
    primary_diagnostic.refresh_from_db()
    assert primary_diagnostic.start_time is not None


def test_primary_diagnostics_get(api_client, specialist, primary_diagnostic, auth_kwargs):
    primary_diagnostic.start_time = None
    primary_diagnostic.save()
    response = api_client.get(reverse("primary_diagnostics-list"))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0
