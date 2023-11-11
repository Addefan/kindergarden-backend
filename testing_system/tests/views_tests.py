import datetime
import random
from http import HTTPStatus

import pytest
from django.urls import reverse

from consultations.services import MOSCOW_TZ
from testing_system.models import Session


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


def check_response_for_list(client, path_name: str, *args, filters: dict = None):
    response = client.get(reverse(path_name, args=args), data=filters)

    assert response.status_code == HTTPStatus.OK
    return response


def test_get_tests(client, test_with_auth_user):
    response = check_response_for_list(client, "test_list")

    assert test_with_auth_user.name in response.content.decode()


def test_get_tests_with_search(client, test_with_auth_user):
    response = check_response_for_list(client, "test_list", filters={"search": test_with_auth_user.name})

    assert test_with_auth_user.name in response.content.decode()


def test_get_tests_with_search_empty(client, test_with_auth_user):
    response = check_response_for_list(client, "test_list", filters={"search": random.randint(10000, 52689)})

    assert test_with_auth_user.name not in response.content.decode()


def get_field_and_value_for_request(test, field):
    value = getattr(test, field)
    if isinstance(value, datetime.datetime):
        field = f"{field}_0"
        value = value.strftime("%Y-%m-%d")
    return field, value


@pytest.mark.parametrize("field", ["name", "created_at", "updated_at"])
def test_get_tests_with_filter_by_field(client, test_with_auth_user, field):
    field, value = get_field_and_value_for_request(test_with_auth_user, field)
    response = check_response_for_list(client, "test_list", filters={field: value})

    assert test_with_auth_user.name in response.content.decode()


def test_get_sessions(client, session_with_auth_user):
    response = check_response_for_list(client, "session_list", session_with_auth_user.test.id)

    assert session_with_auth_user.child.first_name in response.content.decode()


@pytest.mark.parametrize("field", ["started_at", "child"])
def test_get_sessions_with_filter_by_field(client, session_with_auth_user, field):
    field, value = get_field_and_value_for_request(session_with_auth_user, field)
    response = check_response_for_list(client, "session_list", session_with_auth_user.test.id, filters={field: value})

    assert session_with_auth_user.child.first_name in response.content.decode()


def test_get_sessions_with_filter_by_group(client, session_with_auth_user):
    response = check_response_for_list(
        client, "session_list", session_with_auth_user.test.id, filters={"group": session_with_auth_user.child.group.id}
    )

    assert session_with_auth_user.child.first_name in response.content.decode()


def test_get_session(client, session_with_auth_user):
    response = client.get(
        reverse(
            "session_detail",
            kwargs={"test_id": session_with_auth_user.test.id, "session_id": session_with_auth_user.id},
        )
    )

    assert session_with_auth_user.test.name in response.content.decode()


def test_create_session(client, test_with_questions, child):
    client.force_login(user=test_with_questions.author)
    questions = test_with_questions.questions.all()
    variants = questions[0].variants.all()
    data = {
        "form-0-variants": variants[0].id,
        "child": child.id,
        "test": test_with_questions.id,
        "started_at": datetime.datetime.now().astimezone(MOSCOW_TZ),
        "form-TOTAL_FORMS": len(questions),
        "form-INITIAL_FORMS": 0,
    }

    url = f'{reverse("session_create", args=(test_with_questions.hash, ))}?child_id={child.id}'
    response = client.post(url, data=data)

    assert response.status_code == HTTPStatus.FOUND
    assert Session.objects.count() == 1
