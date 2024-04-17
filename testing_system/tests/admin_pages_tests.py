import http
from operator import attrgetter

from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.shortcuts import reverse
from django.test import override_settings

from testing_system.enums import YandexFormResultStatus
from testing_system.tests.factories import YandexFormResultFactory


@override_settings(CELERY_TASK_ALWAYS_EAGER=True, EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend")
def base_test_marked_applications_action(client, admin_user, status, action_name):
    batch_size = 10
    client.force_login(admin_user)

    yandexformresult_instances = YandexFormResultFactory.create_batch(batch_size, status=YandexFormResultStatus.queued)
    url = reverse("admin:%s_%s_changelist" % ("testing_system", "yandexformresult"))
    response = client.post(
        url,
        data={"action": action_name, ACTION_CHECKBOX_NAME: list(map(attrgetter("pk"), yandexformresult_instances))},
        follow=True,
    )
    assert response.status_code == http.HTTPStatus.OK

    for instance in yandexformresult_instances:
        instance.refresh_from_db()
        assert instance.status == status


def test_accept_marked_applications_action(client, admin_user):
    base_test_marked_applications_action(
        client, admin_user, YandexFormResultStatus.accepted, "accept_marked_applications"
    )


def test_decline_marked_applications_action(client, admin_user):
    base_test_marked_applications_action(
        client, admin_user, YandexFormResultStatus.declined, "decline_marked_applications"
    )
