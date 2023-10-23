from datetime import datetime, timedelta

import pytest
from datetimerange import DateTimeRange

from consultations.services import MOSCOW_TZ, remove_non_available_slots, get_slots_related_info
from consultations.enums import SignupType
from consultations.models import Consultation
from staff.models import Specialist


@pytest.fixture
def consultation_info(specialist) -> tuple[Specialist, datetime, datetime]:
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
        end_time=first_cons_end.astimezone(MOSCOW_TZ),
    )

    return specialist, first_cons_start, first_cons_end


def test_non_available_slots_removing(consultation_info):
    specialist, consultation_start, consultation_end = consultation_info
    consultations, holidays, lessons, events = get_slots_related_info(specialist)

    non_available_slots = []
    right_intersected_start = consultation_end - timedelta(minutes=5)
    right_intersected_end = right_intersected_start + timedelta(minutes=30)
    non_available_slots.append(
        DateTimeRange(right_intersected_start.astimezone(MOSCOW_TZ), right_intersected_end.astimezone(MOSCOW_TZ))
    )

    left_intersected_end = consultation_start + timedelta(minutes=5)
    left_intersected_start = left_intersected_end - timedelta(minutes=30)
    non_available_slots.append(
        DateTimeRange(left_intersected_start.astimezone(MOSCOW_TZ), left_intersected_end.astimezone(MOSCOW_TZ))
    )

    inside_intersected_start = consultation_start + timedelta(minutes=1)
    inside_intersected_end = consultation_end - timedelta(minutes=1)
    non_available_slots.append(
        DateTimeRange(inside_intersected_start.astimezone(MOSCOW_TZ), inside_intersected_end.astimezone(MOSCOW_TZ))
    )

    remove_non_available_slots(non_available_slots, consultations, lessons, events, holidays)
    assert len(non_available_slots) == 0


def test_available_slots_getting(consultation_info):
    specialist, consultation_start, consultation_end = consultation_info
    consultations, holidays, lessons, events = get_slots_related_info(specialist)

    available_slots = []
    not_intersected_start = consultation_end
    not_intersected_end = consultation_end + timedelta(minutes=30)
    available_slots.append(
        DateTimeRange(not_intersected_start.astimezone(MOSCOW_TZ), not_intersected_end.astimezone(MOSCOW_TZ))
    )
    remove_non_available_slots(available_slots, consultations, lessons, events, holidays)
    assert len(available_slots) == 1
