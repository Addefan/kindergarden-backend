from http import HTTPStatus

import pytest
from django.urls import reverse


def test_create_test(client, user_for_specialist_creation):
    client.force_login(user_for_specialist_creation)
    data_post = {"name": "create test"}
    response = client.post(reverse("test_create"), data=data_post)

    assert response.status_code == HTTPStatus.OK
    assert "create test" in response.content.decode()


def test_update_test(client, test_with_auth_user):
    data_put = {"name": "new"}
    response = client.post(reverse("test_update", args=(test_with_auth_user.id,)), data=data_put)

    assert response.status_code == HTTPStatus.OK
    assert "new" in response.content.decode()


def test_delete_test(client, test_with_auth_user):
    response = client.delete(reverse("test_delete", args=(test_with_auth_user.id,)))

    assert response.status_code == HTTPStatus.FOUND


def check_response_for_list_tests(client, filters: dict = None):
    response = client.get(reverse("test_list"), data=filters)

    assert response.status_code == HTTPStatus.OK
    return response


def test_get_tests(client, test_with_auth_user):
    response = check_response_for_list_tests(client)

    assert test_with_auth_user.name in response.content.decode()


def get_tests_with_search(client, test_with_auth_user):
    response = check_response_for_list_tests(client, filters={"search": test_with_auth_user.name})

    assert test_with_auth_user.name in response.content.decode()


def get_tests_with_search_empty(client, test_with_auth_user):
    response = check_response_for_list_tests(client, filters={"search": ""})

    assert test_with_auth_user.name not in response.content.decode()


@pytest.mark.parametrize("field", ["name", "created_at", "updated_at"])
def get_tests_with_filter_by_field(client, test_with_auth_user, field):
    value = getattr(test_with_auth_user, field)
    response = check_response_for_list_tests(client, filters={field: getattr(test_with_auth_user, field)})

    assert value in response.content.decode()
