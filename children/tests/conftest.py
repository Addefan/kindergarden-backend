import pytest

from children.tests.factories import AnamnesisFactory, ApplicationFactory


@pytest.fixture
def anamnesis(child):
    return AnamnesisFactory(child=child)


@pytest.fixture
def application(child):
    return ApplicationFactory(child=child)
