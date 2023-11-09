import pytest

from staff.test.factories import EventFactory


@pytest.fixture
def event(specialist):
    return EventFactory(specialist=specialist)
