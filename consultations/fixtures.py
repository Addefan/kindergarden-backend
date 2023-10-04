from datetime import datetime, timedelta

import pytest

from consultations.enums import SignupType
from consultations.models import Consultation
from consultations.services import MOSCOW_TZ
from staff.models import Specialist


@pytest.fixture
def consultation_times(specialist) -> tuple[Specialist, datetime, datetime]:
    """A fixture to return next days first possible consultation start and end times"""
    first_cons_start = (datetime.now() + timedelta(days=1)).replace(hour=5, minute=0, second=0, microsecond=0)
    first_cons_end = first_cons_start + timedelta(minutes=30)
    Consultation.objects.create(
        full_name="Full Name",
        phone_number="7(999)9999999",
        email="example@example.com",
        child_age=3,
        specialist=specialist,
        type=SignupType.consultation,
        start_time=first_cons_start.astimezone(MOSCOW_TZ),
        end_time=first_cons_end.astimezone(MOSCOW_TZ)
    )

    return specialist, first_cons_start, first_cons_end
