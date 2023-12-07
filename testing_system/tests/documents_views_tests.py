from http import HTTPStatus

import pytest
from django.urls import reverse

CONTENT_TYPE_JSON = "application/json"
CONTENT_TYPE_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
CONTENT_TYPE_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def check_response(client, path_name, *args):
    url = reverse(path_name, args=args)
    response = client.get(url)

    assert response.status_code == HTTPStatus.OK

    return response


def test_export_test_json(client, test_with_auth_user):
    response = check_response(client, "export_json", test_with_auth_user.id)

    assert response.get("Content-Type") == CONTENT_TYPE_JSON
    assert "attachment" in response.get("Content-Disposition")


def test_export_test_docx(client, test_with_auth_user):
    response = check_response(client, "export_docx", test_with_auth_user.id)

    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert "attachment" in response.get("Content-Disposition")


def test_download_test_answers(client, test_with_auth_user):
    response = check_response(client, "download_answers", test_with_auth_user.id)
    file_name = test_with_auth_user.slug if test_with_auth_user.slug else test_with_auth_user.id

    assert response.get("Content-Type") == CONTENT_TYPE_XLSX
    assert response.get("Content-Disposition") == f'attachment; filename="{file_name}_answers.xlsx"'


def test_parent_has_no_access_to_download_test_answers(client, user_parent, test):
    client.force_login(user_parent)
    response = client.get(reverse("download_answers", args=(test.id,)))

    assert response.status_code == HTTPStatus.FORBIDDEN


def test_download_interpretation_docx(client, session_with_auth_user):
    response = check_response(client, "download_interpretation_docx", session_with_auth_user.id)

    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert (
        response.get("Content-Disposition")
        == f'attachment; filename="interpretation_{session_with_auth_user.test.slug}.docx"'
    )


def test_download_ind_edu_program_text_docx(client, session_with_auth_user):
    response = check_response(client, "download_ind_edu_program_text_docx", session_with_auth_user.id)

    assert response.get("Content-Type") == CONTENT_TYPE_DOCX
    assert (
        response.get("Content-Disposition")
        == f'attachment; filename="ind_edu_program_text_{session_with_auth_user.test.slug}.docx"'
    )
