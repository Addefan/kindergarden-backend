from datetime import datetime

from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token

from consultations.services import MOSCOW_TZ
from testing_system.tests.factories import SessionFactory


def test_redirect_to_testing_system_from_frontend(api_client, user_for_specialist_creation):
    token = Token.objects.create(user=user_for_specialist_creation)
    response = api_client.get(f"{reverse('login_check')}?token={token.key}")

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == reverse("test_list")


def test_get_tests_list(api_client, auth_kwargs, specialist, test, child):
    url = f"{reverse('test-list')}?child_id={child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_get_main_diagnostics(api_client, auth_kwargs, specialist, test):
    response = api_client.get(reverse("diagnostics_list"), **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) > 0


def test_get_main_diagnostics_sessions_group_by_month_for_year(api_client, auth_kwargs, specialist, test, child):
    for month in range(1, 12, 4):
        SessionFactory.create(test=test, child=child, started_at=datetime(2000, month, 1).astimezone(MOSCOW_TZ))
    url = f"{reverse('child_radar_chart')}?child_id={child.id}"
    response = api_client.get(url, **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()[0]["sessions_grouped_by_month"]) == 3
