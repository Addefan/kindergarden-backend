from datetime import datetime, timedelta, date

import pytest

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.services import MOSCOW_TZ, CONSULTATION_DURATION_MINUTES, get_date_with_offset
from consultations.tests.factories import AppointmentFactory
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Event


@pytest.fixture
def consultation() -> Appointment:
    target_datetime = get_date_with_offset(date.today(), hours=9)

    return AppointmentFactory(
        type=AppointmentType.consultation,
        start_time=target_datetime.astimezone(MOSCOW_TZ),
        end_time=(target_datetime + timedelta(minutes=10)).astimezone(MOSCOW_TZ),
    )


@pytest.fixture
def holiday(specialist) -> Holiday:
    tomorrow_date = date.today() + timedelta(days=2)
    holiday = Holiday(date=tomorrow_date)

    return holiday


@pytest.fixture
def event(specialist) -> Event:
    current_datetime = datetime.now()
    event = Event(
        title="Event name",
        description="Event description",
        started_at=current_datetime.astimezone(MOSCOW_TZ),
        ended_at=(current_datetime + timedelta(hours=2)).astimezone(MOSCOW_TZ),
        specialist=specialist,
    )

    return event


@pytest.fixture
def lesson(specialist) -> Lesson:
    current_datetime = datetime.now()
    lesson = Lesson(
        title="Lesson title",
        description="Lesson description",
        specialist=specialist,
        start_date=current_datetime.date(),
        start_time=current_datetime.time(),
        finish_time=(current_datetime + timedelta(minutes=30)).time(),
    )

    return lesson
