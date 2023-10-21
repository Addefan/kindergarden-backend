import os
from datetime import datetime, timedelta, time, date as datetime_date
from itertools import groupby

import pytz
from datetimerange import DateTimeRange
from django.db.models import QuerySet, Q

from consultations.enums import AppointmentType
from consultations.models import Appointment
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Event, Specialist

WORK_START_HOUR = os.environ.get("WORK_START_HOUR", 8)
WORK_END_HOUR = os.environ.get("WORK_END_HOUR", 18)
LUNCH_START_HOUR = os.environ.get("LUNCH_START_HOUR", 12)
LUNCH_END_HOUR = os.environ.get("LUNCH_END_HOUR", 14)
CONSULTATION_DURATION_MINUTES = os.environ.get("CONSULTATION_DURATION_MINUTES", 30)
MOSCOW_TZ = pytz.timezone("Europe/Moscow")


def get_slots_related_info(specialist: Specialist, time_bound: datetime = datetime.now(pytz.utc))\
        -> tuple[QuerySet[Appointment], QuerySet[Holiday], QuerySet[Lesson], QuerySet[Event]]:
    """Getting needed info to remove non-available slots"""
    holidays = Holiday.objects.filter(date__gte=time_bound).all()
    events = Event.objects.filter(Q(specialist=specialist) & Q(started_at__gte=time_bound)).all()
    lessons = Lesson.objects.filter(Q(specialist=specialist) & Q(start_date__lte=time_bound)).all()
    consultations = Appointment.objects.filter(
        Q(specialist=specialist) & Q(start_time__gte=time_bound) & Q(type=AppointmentType.consultation)
    ).all()

    return consultations, holidays, lessons, events


def get_date_with_offset(date: datetime.date, hours: int, minutes: int = 0) -> datetime:
    """Making datetime from date with given hours and minutes offset"""
    datetime_obj: datetime = datetime.strptime(str(date), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours, minutes=minutes)


def create_daily_slots(work_range: DateTimeRange) -> list[DateTimeRange]:
    """Creating timeslots inside of one day"""
    slots = []
    consultation_time = timedelta(minutes=CONSULTATION_DURATION_MINUTES)

    for half_hour_slot in work_range.range(consultation_time):
        half_hour_utc_slot = half_hour_slot.astimezone(pytz.utc)
        half_hour_range = DateTimeRange(half_hour_utc_slot, half_hour_utc_slot + consultation_time)
        slots.append(half_hour_range)

    return slots


def get_possible_slots(days_ahead: int) -> list[DateTimeRange]:
    """Creating timeslots for given days ahead"""
    slots = []
    week_ahead = DateTimeRange(start_datetime=datetime.today() + timedelta(days=1),
                               end_datetime=datetime.today() + timedelta(days=days_ahead))

    for day in week_ahead.range(timedelta(days=1)):
        if day.weekday() < 5:
            date = day.date()
            daily_working_range = DateTimeRange(
                get_date_with_offset(date, WORK_START_HOUR),
                get_date_with_offset(date, WORK_END_HOUR - 1, minutes=CONSULTATION_DURATION_MINUTES)
            )

            daily_slots = create_daily_slots(daily_working_range)
            slots.extend(daily_slots)

    return slots


def remove_intersecting_slots(slots: list[DateTimeRange], intersecting_slots: list[DateTimeRange]) -> None:
    """Deleting intersecting slots from slots list"""
    for intersecting_slot in intersecting_slots:
        slots.remove(intersecting_slot)


def is_slot_intersecting_lunch(slot: DateTimeRange) -> bool:
    if LUNCH_START_HOUR <= slot.start_datetime.astimezone(MOSCOW_TZ).hour < LUNCH_END_HOUR \
            or LUNCH_START_HOUR < slot.end_datetime.astimezone(MOSCOW_TZ).hour < LUNCH_END_HOUR:
        return True
    return False


def is_slot_intersecting_time_bounds(slot: DateTimeRange, left_bound: time, right_bound: time) -> bool:
    if left_bound <= slot.start_datetime.astimezone(MOSCOW_TZ).time() < right_bound \
            or left_bound < slot.end_datetime.astimezone(MOSCOW_TZ).time() <= right_bound:
        return True
    return False


def remove_non_available_slots(slots: list[DateTimeRange], consultations: QuerySet[Appointment] | list[Appointment],
                               lessons: QuerySet[Lesson] | list[Lesson], events: QuerySet[Event] | list[Event],
                               holidays: QuerySet[Holiday] | list[Holiday]) -> None:
    """Delete non-available slots in given timeslots"""
    for consultation in consultations:
        # 9:00-9:30 and 9:30-10:00 are counting as intersecting, so we shift existing consultation ranges by one minute
        consultation_range = DateTimeRange(consultation.start_time + timedelta(minutes=1),
                                           consultation.end_time - timedelta(minutes=1))
        intersecting_slots = [slot for slot in slots if consultation_range.is_intersection(slot)]
        remove_intersecting_slots(slots, intersecting_slots)

    for event in events:
        event_range = DateTimeRange(event.started_at, event.ended_at)
        intersecting_slots = [slot for slot in slots if event_range.is_intersection(slot)]
        remove_intersecting_slots(slots, intersecting_slots)

    for holiday in holidays:
        intersecting_slots = [slot for slot in slots if slot.start_datetime.date() == holiday.date]
        remove_intersecting_slots(slots, intersecting_slots)

    for lesson in lessons:
        intersecting_slots = [slot for slot in slots
                              if is_slot_intersecting_time_bounds(slot, lesson.start_time, lesson.finish_time)]
        remove_intersecting_slots(slots, intersecting_slots)

    intersecting_slots = [slot for slot in slots if is_slot_intersecting_lunch(slot)]
    remove_intersecting_slots(slots, intersecting_slots)


def create_slots_grouped_by_day_objects(slots: list[DateTimeRange]) -> list[dict]:
    """Creating JSON-like objects from list of slots (grouped by day)"""
    objects = [{"date": date, "timeslots": [
        {"start": rng.start_datetime.astimezone(MOSCOW_TZ), "end": rng.end_datetime.astimezone(MOSCOW_TZ)}
        for rng in items]} for date, items in groupby(slots, key=lambda x: x.start_datetime.date())]
    return objects


def get_specialist_available_slots(consultations: QuerySet[Appointment], events: QuerySet[Event],
                                   lessons: QuerySet[Lesson], holidays: QuerySet[Holiday],
                                   days_ahead: int = 30) -> list[dict[datetime, list[DateTimeRange]]]:
    """Getting consultation timeslots for one specialist"""
    slots = get_possible_slots(days_ahead=days_ahead)
    remove_non_available_slots(
        slots=slots,
        events=events,
        lessons=lessons,
        holidays=holidays,
        consultations=consultations,
    )
    slots_grouped_by_day_objects = create_slots_grouped_by_day_objects(slots)

    return slots_grouped_by_day_objects
