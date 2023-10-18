from datetime import timedelta

import pytest
from datetimerange import DateTimeRange

from consultations.fixtures import consultation, holiday
from consultations.services import MOSCOW_TZ, remove_non_available_slots, get_date_with_offset


def test_consultation_intersected_slots_removing(consultation) -> None:
    non_available_slots: list[DateTimeRange] = []
    # right intersection
    non_available_slots.append(DateTimeRange(
        (consultation.end_time - timedelta(minutes=5)).astimezone(MOSCOW_TZ),
        (consultation.end_time + timedelta(minutes=25)).astimezone(MOSCOW_TZ)
    ))
    # left intersection
    non_available_slots.append(DateTimeRange(
        (consultation.start_time - timedelta(minutes=25)).astimezone(MOSCOW_TZ),
        (consultation.start_time + timedelta(minutes=5)).astimezone(MOSCOW_TZ)
    ))
    # nested intersection
    non_available_slots.append(DateTimeRange(
        (consultation.start_time + timedelta(minutes=1)).astimezone(MOSCOW_TZ),
        (consultation.end_time - timedelta(minutes=1)).astimezone(MOSCOW_TZ)
    ))

    remove_non_available_slots(non_available_slots, [consultation], [], [], [])
    assert len(non_available_slots) == 0


def test_holiday_intersected_slots_removing(holiday) -> None:
    non_available_slots: list[DateTimeRange] = [DateTimeRange(
        get_date_with_offset(date=holiday.date, hours=5).astimezone(MOSCOW_TZ),
        get_date_with_offset(date=holiday.date, hours=5, minutes=30).astimezone(MOSCOW_TZ)
    )]

    remove_non_available_slots(non_available_slots, [], [], [], holidays=[holiday])
    assert len(non_available_slots) == 0


def test_available_slots_getting(consultation, holiday):
    available_slots = []
    not_intersected_start = consultation.end_time
    not_intersected_end = consultation.end_time + timedelta(minutes=30)
    available_slots.append(DateTimeRange(
        not_intersected_start.astimezone(MOSCOW_TZ), not_intersected_end.astimezone(MOSCOW_TZ)
    ))
    remove_non_available_slots(available_slots, [consultation], [], [], [holiday])
    assert len(available_slots) == 1
