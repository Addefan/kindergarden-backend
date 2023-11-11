import pytest

from staff.tests.factories import EventFactory, PedagogicalCertificationFactory


@pytest.fixture
def event(specialist):
    return EventFactory(specialist=specialist)


@pytest.fixture
def pedagogical_certification(specialist):
    return PedagogicalCertificationFactory(specialist=specialist)
