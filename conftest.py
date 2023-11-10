import pytest
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from factories import (
    UserForSpecialistFactory,
    ChildFactory,
    GroupFactory,
    UserParentFactory,
    SuperUserFactory,
    ParentFactory,
)
from staff.models import Specialist, Feedback


@pytest.fixture(autouse=True)
def enable_db_access_for_tests(db):
    pass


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
def group():
    return GroupFactory()


@pytest.fixture
def child(user_parent, group):
    return ChildFactory(user=user_parent, group=group)


@pytest.fixture
def user_for_specialist_creation():
    return UserForSpecialistFactory()


@pytest.fixture
def specialist(user_for_specialist_creation):
    specialist = Specialist.objects.create(user=user_for_specialist_creation, position="teacher")

    return specialist


@pytest.fixture
def parent(user_parent):
    return ParentFactory(user=user_parent)


@pytest.fixture
def feedback(specialist, child):
    feedback = Feedback.objects.create(child=child, text="all is correct", author=specialist, is_internal=True)

    return feedback.id


@pytest.fixture
def specialist_auth_kwargs(specialist):
    specialist = specialist
    token = Token.objects.create(user=specialist.user)

    return {"HTTP_AUTHORIZATION": f"Token {token.key}"}


@pytest.fixture
def superuser_auth_kwargs(superuser):
    token = Token.objects.create(user=superuser)

    return {"HTTP_AUTHORIZATION": f"Token {token.key}"}


@pytest.fixture
def parent_auth_kwargs(user_parent):
    token = Token.objects.create(user=user_parent)

    return {"HTTP_AUTHORIZATION": f"Token {token.key}"}
