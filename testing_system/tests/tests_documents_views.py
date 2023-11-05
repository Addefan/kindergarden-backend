import pytest

from django.urls import reverse

from testing_system.tests.utils import auth_client, CONTENT_TYPE_JSON, CONTENT_TYPE_DOCX, CONTENT_TYPE_XLSX


@pytest.mark.django_db
def test_export_test_json(client, api_client, test, user_for_specialist_creation):
    auth_client(client, user_for_specialist_creation)
    url = reverse("export_json", kwargs={"id": test.id})
    response = client.get(url)

    assert response.status_code == 200
    assert response.get("Content-Type") == CONTENT_TYPE_JSON
    assert "attachment" in response.get("Content-Disposition")


@pytest.mark.django_db
def test_export_test_docx(client, test, user_for_specialist_creation):
    auth_client(client, user_for_specialist_creation)
    url = reverse("export_docx", kwargs={"id": test.id})
    response = client.get(url)

    assert response.status_code == 200
    assert response.get("Content-Type") == (CONTENT_TYPE_DOCX or "application/octet-stream")
    assert "attachment" in response.get("Content-Disposition")


@pytest.mark.django_db
def test_download_test_answers(client, test, user_for_specialist_creation):
    auth_client(client, user_for_specialist_creation)
    url = reverse("download_answers", kwargs={"test_id": test.id})
    response = client.get(url)

    file_name = test.slug if test.slug else test.id

    assert response.status_code == 200
    assert response.get("Content-Type") == CONTENT_TYPE_XLSX
    assert response.get("Content-Disposition") == f'attachment; filename="{file_name}_answers.xlsx"'


@pytest.mark.django_db
def test_download_interpretation_docx(client, session, user_for_specialist_creation):
    auth_client(client, user_for_specialist_creation)
    url = reverse("download_interpretation_docx", kwargs={"session_id": session.id})
    response = client.get(url)

    assert response.status_code == 200
    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert response.get("Content-Disposition") == f'attachment; filename="interpretation_{session.test.slug}.docx"'


@pytest.mark.django_db
def test_download_ind_edu_program_text_docx(client, session, user_for_specialist_creation):
    auth_client(client, user_for_specialist_creation)
    url = reverse("download_ind_edu_program_text_docx", kwargs={"session_id": session.id})
    response = client.get(url)

    assert response.status_code == 200
    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert (
        response.get("Content-Disposition") == f'attachment; filename="ind_edu_program_text_{session.test.slug}.docx"'
    )
