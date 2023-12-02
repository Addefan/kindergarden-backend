import pytest

from parents.tests.factories import PassportFactory


@pytest.fixture
def passport(parent):
    return PassportFactory(parent=parent)
