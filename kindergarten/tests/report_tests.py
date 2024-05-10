from datetime import date, timedelta

from django.shortcuts import reverse
from rest_framework import status

from kindergarten.tests.factories import MenuFactory


def test_report_retrieve_without_dates(api_client, auth_kwargs, superuser):
    response = api_client.get(reverse("report_by_days"), **auth_kwargs(superuser))

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_empty_report_retrieve(api_client, auth_kwargs, superuser):
    today = date.today()
    start = today - timedelta(days=2)
    end = today + timedelta(days=1)

    response = api_client.get(
        f"{reverse('report_by_days')}?" f"start_date={end.strftime('%Y-%m-%d')}&end_date={start.strftime('%Y-%m-%d')}",
        **auth_kwargs(superuser),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_report_retrieve(api_client, auth_kwargs, superuser):
    today = date.today()
    MenuFactory.create(date=today)

    response = api_client.get(
        f"{reverse('report_by_days')}?"
        f"start_date={today.strftime('%Y-%m-%d')}&end_date={today.strftime('%Y-%m-%d')}",
        **auth_kwargs(superuser),
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().pop().get("menu")) == 1


def test_empty_report_donwload(api_client, auth_kwargs, superuser):
    today = date.today()
    start = today - timedelta(days=2)
    end = today + timedelta(days=1)

    response = api_client.get(
        f"{reverse('download_report')}?" f"start_date={end.strftime('%Y-%m-%d')}&end_date={start.strftime('%Y-%m-%d')}",
        **auth_kwargs(superuser),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_report_download(api_client, auth_kwargs, superuser):
    today = date.today()
    MenuFactory.create(date=today)

    response = api_client.get(
        f"{reverse('download_report')}?"
        f"start_date={today.strftime('%Y-%m-%d')}&end_date={today.strftime('%Y-%m-%d')}",
        **auth_kwargs(superuser),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Disposition").startswith("attachment; filename=report_")
