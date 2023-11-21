from django.urls import reverse
from rest_framework import status


def test_date_grouped_appointments_get(api_client, specialist, auth_kwargs, consultation, primary_diagnostic):
    response = api_client.get(reverse("appointments"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0
