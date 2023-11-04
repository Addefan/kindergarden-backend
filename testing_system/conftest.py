from datetime import datetime, timedelta

import pytest

from consultations.services import MOSCOW_TZ
from testing_system.models import Test, Session


@pytest.fixture
def test(user_for_specialist_creation) -> Test:
    test = Test.objects.create(name="Test name", description="Test description", author=user_for_specialist_creation)

    return test


@pytest.fixture
def session(test, child):
    current_datetime = datetime.now()
    session = Session.objects.create(
        test=test,
        child=child,
        started_at=(current_datetime - timedelta(hours=1)).astimezone(MOSCOW_TZ),
        ended_at=current_datetime.astimezone(MOSCOW_TZ),
        interpretation_text="Interpretation text for test session",
        ind_edu_program_text=" Individual educational program text for test session",
        score_count=10,
    )

    return session
