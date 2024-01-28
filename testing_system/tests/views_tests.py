import datetime
import random
from http import HTTPStatus

import pytest
from django.urls import reverse

from children.models import Child
from consultations.services import MOSCOW_TZ
from factories import GroupFactory, ChildFactory
from testing_system.models import Session
from testing_system.tests.factories import TestFactory, SessionFactory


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


@pytest.mark.skip(reason="external issues")
def test_specialist_has_only_own_child_sessions(client, session_with_auth_user):
    session = SessionFactory(test=session_with_auth_user.test)
    response = check_response_for_list(client, "session_list", session_with_auth_user.test.id)

    assert session.child.first_name not in response.content.decode()


def test_not_specialist_has_access_for_session_list(client, superuser, session):
    client.force_login(superuser)
    response = check_response_for_list(client, "session_list", session.test.id)

    assert session.child.first_name in response.content.decode()


def test_get_session(client, session_with_auth_user):
    response = client.get(
        reverse(
            "session_detail",
            kwargs={"test_id": session_with_auth_user.test.id, "session_id": session_with_auth_user.id},
        )
    )

    assert session_with_auth_user.test.name in response.content.decode()


@pytest.mark.skip(reason="external issues")
def test_specialist_has_no_access_to_other_child_session(client, session_with_auth_user):
    session = SessionFactory(test=session_with_auth_user.test)
    response = client.get(
        reverse(
            "session_detail",
            kwargs={"test_id": session_with_auth_user.test.id, "session_id": session.id},
        )
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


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

    url = f'{reverse("session_create", args=(test_with_questions.hash,))}?child_id={child.id}'
    response = client.post(url, data=data)

    assert response.status_code == HTTPStatus.FOUND
    assert Session.objects.count() == 1


def test_get_tests_results(client, user_parent, test):
    child = ChildFactory(user=user_parent)
    session = SessionFactory(test=test, child=child)

    client.force_login(user_parent)
    url = f"{reverse('tests_results')}?child_id={child.id}"
    response = client.get(url)

    assert response.status_code == HTTPStatus.OK
    assert test.name in response.content.decode()
    assert session.interpretation_text in response.content.decode()


def test_get_main_tests_with_child_id_success(client, test, child):
    test_not_main = TestFactory(
        is_main=False,
    )
    session = client.session
    session["child_id"] = child.id
    session.save()

    response = client.get(reverse("subject_areas"))

    assert response.status_code == HTTPStatus.OK
    assert test.name in response.content.decode()
    assert test_not_main is not response.content.decode()


def test_get_list_age_range(client):
    response = client.get(reverse("external"))

    assert response.status_code == HTTPStatus.OK


def test_create_external_child(client):
    data_post = {"first_name": "First_name", "last_name": "Last_name", "birthday": datetime.date(2021, 1, 1)}
    response = client.post(reverse("external_child"), data=data_post)

    assert response.status_code == HTTPStatus.FOUND
    assert Child.objects.count() == 1


def test_get_specialist_groups(client, group_with_specialist):
    client.force_login(group_with_specialist.specialists.all()[0].user)
    response = client.get(reverse("select_group"))

    assert response.status_code == HTTPStatus.OK
    assert group_with_specialist.name in response.content.decode()


def test_select_specialist_group(client, group_with_specialist):
    client.force_login(group_with_specialist.specialists.all()[0].user)
    response = client.post(reverse("select_group"), data={"group": group_with_specialist.id})

    assert response.status_code == HTTPStatus.FOUND


def test_get_group_children(client, child, test_with_auth_user):
    group = GroupFactory(child_set=[child])

    response = client.get(reverse("select_child"), data={"group": group.id, "test": test_with_auth_user.hash})

    assert response.status_code == HTTPStatus.OK
    assert child.first_name in response.content.decode()


def test_select_child(client, child, test_with_auth_user):
    group = GroupFactory(child_set=[child])

    response = client.post(
        reverse("select_child"), data={"group": group.id, "test": test_with_auth_user.hash, "child": child.id}
    )

    assert response.status_code == HTTPStatus.FOUND


def test_get_subject_areas_without_child_id_failed(client):
    response = client.get(reverse("subject_areas"))
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == "/testing_system/external/"
