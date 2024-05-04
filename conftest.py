from typing import Type

import pytest
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from children.models import Child
from factories import (
    UserForSpecialistFactory,
    ChildFactory,
    GroupFactory,
    UserParentFactory,
    SuperUserFactory,
    ParentFactory,
    SupervisorFactory,
)
from kindergarten.tests.factories import LessonFactory
from staff.models import Specialist, Feedback
from users.models import BaseUser


@pytest.fixture(autouse=True)
def enable_db_access_for_tests(db):
    pass


@pytest.fixture(autouse=True)
def override_settings(settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user_parent():
    return UserParentFactory()


@pytest.fixture
def superuser():
    return SuperUserFactory()


@pytest.fixture
def supervisor():
    return SupervisorFactory()


@pytest.fixture
def group():
    return GroupFactory()


@pytest.fixture
def group_with_specialist(specialist):
    return GroupFactory(specialists=specialist)


@pytest.fixture
def child(user_parent, group) -> Child:
    return ChildFactory(user=user_parent, group=group)


@pytest.fixture
def child_with_specialist(user_parent, group_with_specialist):
    return ChildFactory(user=user_parent, group=group_with_specialist)


@pytest.fixture
def user_for_specialist_creation():
    return UserForSpecialistFactory()


@pytest.fixture
def specialist(user_for_specialist_creation):
    specialist = Specialist.objects.create(user=user_for_specialist_creation, position="teacher")

    return specialist


@pytest.fixture
def specialist_with_not_empty_group(user_parent, group_with_specialist):
    ChildFactory(user=user_parent, group=group_with_specialist)
    return group_with_specialist.specialists.all()[0]


@pytest.fixture
def parent(user_parent):
    return ParentFactory(user=user_parent)


@pytest.fixture
def feedback(specialist, child):
    feedback = Feedback.objects.create(child=child, text="all is correct", author=specialist, is_internal=True)

    return feedback.id


@pytest.fixture
def lesson(specialist):
    return LessonFactory()


def generate_auth_token(user: Type[BaseUser]):
    token, _ = Token.objects.get_or_create(user=user)
    return {"HTTP_AUTHORIZATION": f"Token {token.key}"}


@pytest.fixture
def auth_kwargs():
    return generate_auth_token
