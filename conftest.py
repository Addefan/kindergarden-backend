import pytest
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from factories import UserForSpecialistFactory, ChildFactory, GroupFactory, ParentFactory, SuperUserFactory
from staff.models import Specialist, Feedback


@pytest.fixture(autouse=True)
def enable_db_access_for_tests(db):
    pass


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def parent():
    return ParentFactory()


@pytest.fixture
def superuser():
    return SuperUserFactory()


@pytest.fixture
def group():
    return GroupFactory()


@pytest.fixture
def child(parent, group):
    return ChildFactory(user=parent, group=group)


@pytest.fixture
def user_for_specialist_creation():
    return UserForSpecialistFactory()


@pytest.fixture
def specialist(user_for_specialist_creation):
    specialist = Specialist.objects.create(user=user_for_specialist_creation, position="teacher")

    return specialist


@pytest.fixture
def feedback(specialist, child):
    feedback = Feedback.objects.create(child=child, text="all is correct", author=specialist, is_internal=True)

    return feedback.id


@pytest.fixture
def auth_kwargs(specialist):
    specialist = specialist
    token = Token.objects.create(user=specialist.user)

    return {"HTTP_AUTHORIZATION": f"Token {token.key}"}


@pytest.fixture
def superuser_api_client(api_client, superuser):
    token = Token.objects.create(user=superuser)

    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return api_client
