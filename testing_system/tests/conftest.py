import pytest

from testing_system.tests.factories import TestFactory, SessionFactory


@pytest.fixture
def test(user_for_specialist_creation):
    return TestFactory()


@pytest.fixture
def session(test, child):
    return SessionFactory()
