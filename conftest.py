import pytest
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from children.models import Child
from kindergarten.models import Group
from staff.models import Specialist, Feedback
from users.models import BaseUser


@pytest.fixture(autouse=True)
def enable_db_access_for_tests(db):
    pass


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def parent():
    user = BaseUser.objects.create_user(
        email='parent@example.com',
        password='mypassword',
        first_name='carlos',
        last_name='Doe',
        patronymic='Smith',
        is_email_confirmed=True,
        role='parent'
    )
    user.is_email_confirmed = True
    user.save()

    return user


@pytest.fixture
def group():
    group = Group.objects.create(
        name='Python Group'
    )

    return group


@pytest.fixture
def child(parent, group):
    parent = parent
    group = group
    child = Child.objects.create(
        user=parent,
        group=group,
        first_name='Mike',
        last_name='bogomolov'
    )

    return child


@pytest.fixture
def user_for_specialist_creation():
    user = BaseUser.objects.create_user(
        email='specialist@example.com',
        password='mypassword',
        first_name='andrey',
        last_name='jackson',
        patronymic='Smith',
        is_email_confirmed=True,
        role='specialist'
    )
    user.is_email_confirmed = True
    user.save()

    return user


@pytest.fixture
def specialist(user_for_specialist_creation):
    user = user_for_specialist_creation
    specialist = Specialist.objects.create(
        user=user,
        position='teacher'
    )

    return specialist


@pytest.fixture
def feedback(specialist, child):
    feedback = Feedback.objects.create(
        child=child,
        text='all is correct',
        author=specialist,
        is_internal=True
    )

    return feedback.id


@pytest.fixture
def auth_kwargs(specialist):
    specialist = specialist
    token = Token.objects.create(user=specialist.user)

    return {
        "HTTP_AUTHORIZATION": f'Token {token.key}'
    }
