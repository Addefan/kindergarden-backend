import pytest

from kindergarten.tests.factories import GroupVisitFactory


@pytest.fixture
def group_visit(child):
    return GroupVisitFactory(child=child)


@pytest.fixture
def group_visit_with_specialist(child_with_specialist):
    return GroupVisitFactory(child=child_with_specialist)
