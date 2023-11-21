import random
from datetime import datetime, timedelta, date

import pytest

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.services import MOSCOW_TZ, get_date_with_offset
from consultations.tests.factories import AppointmentFactory
from kindergarten.models import Lesson
from kindergarten.tests.factories import LessonFactory
from management.models import Holiday
from management.tests.factories import HolidayFactory
from staff.models import Event
from staff.tests.factories import EventFactory


def create_time_bounds() -> dict[str, datetime]:
    start_datetime = get_date_with_offset(date.today(), hours=random.randint(8, 11))
    end_datetime = start_datetime + timedelta(minutes=random.randint(10, 30))

    return {"start": start_datetime.astimezone(MOSCOW_TZ), "end": end_datetime.astimezone(MOSCOW_TZ)}


@pytest.fixture
def consultation() -> Appointment:
    time_bounds = create_time_bounds()

    return AppointmentFactory(
        type=AppointmentType.consultation,
        start_time=time_bounds.get("start"),
        end_time=time_bounds.get("end"),
    )


@pytest.fixture
def primary_diagnostic() -> Appointment:
    time_bounds = create_time_bounds()

    return AppointmentFactory(
        type=AppointmentType.diagnostic,
        start_time=time_bounds.get("start"),
        end_time=time_bounds.get("end"),
    )


@pytest.fixture
def holiday() -> Holiday:
    return HolidayFactory(date=date.today() + timedelta(days=2))


@pytest.fixture
def event() -> Event:
    time_bounds = create_time_bounds()

    return EventFactory(
        started_at=time_bounds.get("start"),
        ended_at=time_bounds.get("end"),
    )


@pytest.fixture
def lesson() -> Lesson:
    time_bounds = create_time_bounds()

    return LessonFactory(
        start_date=time_bounds.get("start").date(),
        start_time=time_bounds.get("start").time(),
        finish_time=time_bounds.get("end").time(),
    )
