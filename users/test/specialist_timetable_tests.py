from urllib.parse import urlencode

from django.urls import reverse
from rest_framework import status

from factories import SpecialistFactory
from testing_system.tests.documents_views_tests import CONTENT_TYPE_XLSX


def test_get_specialist_timetable(api_client, auth_kwargs, lesson):
    response = api_client.get(reverse("specialist_timetable"), **auth_kwargs(lesson.specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_check_specialist_timetable_access(api_client, auth_kwargs, lesson):
    specialist = SpecialistFactory()
    response = api_client.get(reverse("specialist_timetable"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 0


def test_get_specialist_with_unavailable_date_filter(api_client, auth_kwargs, specialist):
    date_filter = {"start_date": "2023-04-01", "end_date": "2023-04-31"}
    url = reverse("specialist_timetable") + "?" + urlencode(date_filter)
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_download_specialist_timetable(api_client, auth_kwargs, specialist):
    response = api_client.get(reverse("specialist_timetable_export"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert CONTENT_TYPE_XLSX in response.get("Content-Type")
    assert "attachment" in response.get("Content-Disposition")
