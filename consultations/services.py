from datetime import datetime, timedelta

import pytz
from datetimerange import DateTimeRange
from django.db.models import QuerySet

from consultations.models import Consultation
from management.models import Holiday
from staff.models import Event

WORK_START_HOUR = 8
WORK_END_HOUR = 18
DINNER_START_HOUR = 12
DINNER_END_HOUR = 14
CONSULTATION_DURATION_MINUTES = 30
MOSCOW_TZ = pytz.timezone("Europe/Moscow")


def get_date_with_offset_hours(date: datetime.date, hours: int) -> datetime:
    """Method to make datetime from date with given hours"""
    datetime_obj: datetime = datetime.strptime(str(date), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours)


def check_intersection(new_range: DateTimeRange, existing_ranges: list[DateTimeRange]) -> bool:
    """Method to check if new range is intersecting with existing ones"""
    for existing_range in existing_ranges:
        if existing_range.is_intersection(new_range):
            return True
    return False


def create_daily_slots(work_range: DateTimeRange) -> list[DateTimeRange]:
    """Creating timeslots inside of one day"""
    slots = []
    consultation_time = timedelta(minutes=CONSULTATION_DURATION_MINUTES)

    for half_hour_slot in work_range.range(consultation_time):
        half_hour_utc_slot = half_hour_slot.astimezone(pytz.utc)
        half_hour_range = DateTimeRange(half_hour_utc_slot, half_hour_utc_slot + consultation_time)
        slots.append(half_hour_range)

    return slots


def get_possible_slots(days_ahead: int) -> list:
    """Creating timeslots for given days ahead"""
    slots = []
    week_ahead = DateTimeRange(start_datetime=datetime.today() + timedelta(days=1),
                               end_datetime=datetime.today() + timedelta(days=days_ahead))

    for day in week_ahead.range(timedelta(days=1)):
        if day.weekday() < 5:
            date = day.date()
            daily_working_range = DateTimeRange(
                get_date_with_offset_hours(date, WORK_START_HOUR),
                get_date_with_offset_hours(date, WORK_END_HOUR)
            )

            daily_slots = create_daily_slots(daily_working_range)
            slots.extend(daily_slots)

    return slots


def get_specialist_available_slots(consultations: QuerySet[Consultation], events: QuerySet[Event],
                                   holidays: QuerySet[Holiday], days_ahead: int = 7) -> list[DateTimeRange]:
    """Getting available times for consultation for one specialist"""
    slots = get_possible_slots(days_ahead=days_ahead)

    for consultation in consultations:
        consultation_range = DateTimeRange(consultation.start_time, consultation.end_time)
        intersecting_slots = [slot for slot in slots if consultation_range.is_intersection(slot)]
        for intersecting_slot in intersecting_slots:
            slots.remove(intersecting_slot)

    return slots
