from datetime import datetime, timedelta, date

import pytest

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.services import MOSCOW_TZ
from management.models import Holiday
from staff.models import Specialist


@pytest.fixture
def consultation(specialist) -> Appointment:
    """A fixture to return next days first possible consultation start and end times"""
    first_cons_start = (datetime.now() + timedelta(days=1)).replace(hour=5, minute=0, second=0, microsecond=0)
    first_cons_end = first_cons_start + timedelta(minutes=30)
    consultation = Appointment.objects.create(
        full_name="Full Name",
        phone_number="7(999)9999999",
        email="example@example.com",
        child_age=3,
        specialist=specialist,
        type=AppointmentType.consultation,
        start_time=first_cons_start.astimezone(MOSCOW_TZ),
        end_time=first_cons_end.astimezone(MOSCOW_TZ)
    )

    return consultation


@pytest.fixture
def holiday(specialist) -> Holiday:
    tomorrow_date = date.today() + timedelta(days=2)
    holiday = Holiday(
        date=tomorrow_date
    )

    return holiday
