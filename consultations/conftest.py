from datetime import datetime, timedelta, date

import pytest

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.services import MOSCOW_TZ, CONSULTATION_DURATION_MINUTES
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Event


@pytest.fixture
def consultation(specialist) -> Appointment:
    """A fixture to return next days first possible consultation start and end times"""
    current_datetime = datetime.now()
    consultation = Appointment.objects.create(
        full_name="Full Name",
        phone_number="7(999)9999999",
        email="example@example.com",
        child_age=3,
        specialist=specialist,
        type=AppointmentType.consultation,
        start_time=current_datetime.astimezone(MOSCOW_TZ),
        end_time=(current_datetime + timedelta(minutes=CONSULTATION_DURATION_MINUTES)).astimezone(MOSCOW_TZ),
    )

    return consultation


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
        start_date=current_datetime.date() - timedelta(days=1),
        start_time=current_datetime.time(),
        finish_time=(current_datetime + timedelta(minutes=30)).time(),
    )

    return lesson
