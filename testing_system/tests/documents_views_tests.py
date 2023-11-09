import pytest
from django.urls import reverse
from rest_framework import status

CONTENT_TYPE_JSON = "application/json"
CONTENT_TYPE_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
CONTENT_TYPE_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def test_export_test_json(client, test_with_auth_user):
    url = reverse("export_json", args=(test_with_auth_user.id,))
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Type") == CONTENT_TYPE_JSON
    assert "attachment" in response.get("Content-Disposition")


def test_export_test_docx(client, test_with_auth_user):
    url = reverse("export_docx", args=(test_with_auth_user.id,))
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert "attachment" in response.get("Content-Disposition")


def test_download_test_answers(client, test_with_auth_user):
    url = reverse("download_answers", args=(test_with_auth_user.id,))
    response = client.get(url)

    file_name = test_with_auth_user.slug if test_with_auth_user.slug else test_with_auth_user.id

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Type") == CONTENT_TYPE_XLSX
    assert response.get("Content-Disposition") == f'attachment; filename="{file_name}_answers.xlsx"'


def test_download_interpretation_docx(client, session):
    url = reverse("download_interpretation_docx", args=(session.id,))
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert response.get("Content-Disposition") == f'attachment; filename="interpretation_{session.test.slug}.docx"'


def test_download_ind_edu_program_text_docx(client, session):
    url = reverse("download_ind_edu_program_text_docx", args=(session.id,))
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert (
        response.get("Content-Disposition") == f'attachment; filename="ind_edu_program_text_{session.test.slug}.docx"'
    )
