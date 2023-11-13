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

CONSULTATIONS_WORK_START_HOUR = os.environ.get("CONSULTATIONS_WORK_START_HOUR", 8)
CONSULTATIONS_WORK_END_HOUR = os.environ.get("CONSULTATIONS_WORK_END_HOUR", 18)
DIAGNOSTICS_WORK_START_HOUR = os.environ.get("DIAGNOSTICS_WORK_START_HOUR", 9)
DIAGNOSTICS_WORK_END_HOUR = os.environ.get("DIAGNOSTICS_WORK_END_HOUR", 12)
LUNCH_START_HOUR = os.environ.get("LUNCH_START_HOUR", 12)
LUNCH_END_HOUR = os.environ.get("LUNCH_END_HOUR", 14)
CONSULTATION_DURATION_MINUTES = os.environ.get("CONSULTATION_DURATION_MINUTES", 30)
MOSCOW_TZ = pytz.timezone("Europe/Moscow")


def get_date_with_offset(date: datetime.date, hours: int = 0, minutes: int = 0) -> datetime:
    """Making datetime from date with given hours and minutes offset"""
    datetime_obj: datetime = datetime.strptime(str(date), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours, minutes=minutes)


class SlotsService:
    def __init__(self, specialist: Specialist | None = None, slots: list[DateTimeRange] | None = None):
        self._slots: list[DateTimeRange] = slots or []
        self.specialist: Specialist = specialist

    @property
    def slots(self):
        return self._slots

    def _create_daily_slots(self, work_range: DateTimeRange) -> None:
        """Creating timeslots inside of one day"""
        slots = []
        consultation_time = timedelta(minutes=CONSULTATION_DURATION_MINUTES)

        for half_hour_slot in work_range.range(consultation_time):
            half_hour_utc_slot = half_hour_slot.astimezone(pytz.utc)
            half_hour_range = DateTimeRange(half_hour_utc_slot, half_hour_utc_slot + consultation_time)
            slots.append(half_hour_range)

        self._slots.extend(slots)

    def _get_possible_slots(
        self, start_datetime: datetime, days_ahead: int, start_hour: int, end_hour: int, days_interval: int = 1
    ) -> None:
        """Creating timeslots for given days ahead"""
        ahead_range = DateTimeRange(
            start_datetime=start_datetime, end_datetime=datetime.today() + timedelta(days=days_ahead)
        )

        for day in ahead_range.range(timedelta(days=days_interval)):
            if day.weekday() < 5:
                date = day.date()
                daily_working_range = DateTimeRange(
                    get_date_with_offset(date, start_hour),
                    get_date_with_offset(date, end_hour - 1, minutes=CONSULTATION_DURATION_MINUTES),
                )

                self._create_daily_slots(daily_working_range)

    def _remove_intersecting_slots(self, intersecting_slots: list[DateTimeRange]) -> None:
        """Deleting intersecting slots from slots list"""
        for intersecting_slot in intersecting_slots:
            self._slots.remove(intersecting_slot)

    def _is_slot_intersecting_lunch(self, slot: DateTimeRange) -> bool:
        """Checking if timeslot is intersecting lunchtime"""
        return (
            LUNCH_START_HOUR <= slot.start_datetime.astimezone(MOSCOW_TZ).hour < LUNCH_END_HOUR
            or LUNCH_START_HOUR < slot.end_datetime.astimezone(MOSCOW_TZ).hour < LUNCH_END_HOUR
        )

    def _is_slot_intersecting_lesson(self, slot: DateTimeRange, lesson: Lesson) -> bool:
        """Checking if timeslot is intersecting lesson"""
        if slot.start_datetime.date() != lesson.start_date:
            return False
        start_time, end_time = (
            slot.start_datetime.astimezone(MOSCOW_TZ).time(),
            slot.end_datetime.astimezone(MOSCOW_TZ).time(),
        )
        return any(
            (
                lesson.start_time <= start_time < lesson.finish_time,
                lesson.start_time < end_time <= lesson.finish_time,
                start_time <= lesson.start_time <= lesson.finish_time <= end_time,
            )
        )

    def _get_slots_related_info(
        self, time_bound: datetime = datetime.now(pytz.utc)
    ) -> tuple[QuerySet[Appointment], QuerySet[Holiday], QuerySet[Lesson], QuerySet[Event]]:
        """Getting needed info to remove non-available slots"""
        consultations = Appointment.objects.filter(Q(specialist=self.specialist) & Q(start_time__gte=time_bound))
        holidays = Holiday.objects.filter(date__gte=time_bound)
        lessons = Lesson.objects.filter(Q(specialist=self.specialist) & Q(start_date__gte=time_bound))
        events = Event.objects.filter(Q(specialist=self.specialist) & Q(started_at__gte=time_bound))

        return consultations, holidays, lessons, events

    def _group_slots_by_day(self) -> list[dict]:
        """Creating JSON-like objects from list of slots (grouped by day)"""
        slots_grouped_by_day = [
            {
                "date": date,
                "timeslots": [
                    {"start": rng.start_datetime.astimezone(MOSCOW_TZ), "end": rng.end_datetime.astimezone(MOSCOW_TZ)}
                    for rng in items
                ],
            }
            for date, items in groupby(self._slots, key=lambda x: x.start_datetime.date())
        ]

        return slots_grouped_by_day

    def remove_unavailable_slots(
        self,
        consultations: QuerySet[Appointment] | list[Appointment],
        holidays: QuerySet[Holiday] | list[Holiday],
        lessons: QuerySet[Lesson] | list[Lesson],
        events: QuerySet[Event] | list[Event],
    ) -> None:
        """Delete non-available slots in given timeslots"""
        for consultation in consultations:
            # 9:00-9:30 and 9:30-10:00 are counting as intersecting,
            # so we shift existing consultation ranges by one minute
            consultation_range = DateTimeRange(
                consultation.start_time + timedelta(minutes=1), consultation.end_time - timedelta(minutes=1)
            )
            intersecting_slots = [slot for slot in self._slots if consultation_range.is_intersection(slot)]
            self._remove_intersecting_slots(intersecting_slots)

        for event in events:
            event_range = DateTimeRange(event.started_at + timedelta(minutes=1), event.ended_at - timedelta(minutes=1))
            intersecting_slots = [slot for slot in self._slots if event_range.is_intersection(slot)]
            self._remove_intersecting_slots(intersecting_slots)

        for holiday in holidays:
            intersecting_slots = [slot for slot in self._slots if slot.start_datetime.date() == holiday.date]
            self._remove_intersecting_slots(intersecting_slots)

        for lsn in lessons:
            intersecting_slots = [slot for slot in self._slots if self._is_slot_intersecting_lesson(slot, lsn)]
            self._remove_intersecting_slots(intersecting_slots)

        intersecting_slots = [slot for slot in self._slots if self._is_slot_intersecting_lunch(slot)]
        self._remove_intersecting_slots(intersecting_slots)

    def is_any_slot_free(self) -> bool:
        """Checking if any of self._slots free"""
        consultations, holidays, lessons, events = self._get_slots_related_info()
        self.remove_unavailable_slots(consultations=consultations, holidays=holidays, lessons=lessons, events=events)
        print(self._slots)

        return len(self._slots) > 0

    def get_specialists_consultation_available_slots(
        self,
        consultations: QuerySet[Appointment],
        holidays: QuerySet[Holiday],
        lessons: QuerySet[Lesson],
        events: QuerySet[Event],
        days_ahead: int = 30,
    ) -> list[dict[datetime, list[DateTimeRange]]]:
        """Getting consultation timeslots for one specialist"""
        self._get_possible_slots(
            start_datetime=datetime.today() + timedelta(days=1),
            days_ahead=days_ahead,
            start_hour=CONSULTATIONS_WORK_START_HOUR,
            end_hour=CONSULTATIONS_WORK_END_HOUR,
        )
        self.remove_unavailable_slots(consultations=consultations, holidays=holidays, lessons=lessons, events=events)

        return self._group_slots_by_day()

    def get_specialists_diagnostic_available_slots(
        self,
        consultations: QuerySet[Appointment],
        holidays: QuerySet[Holiday],
        lessons: QuerySet[Lesson],
        events: QuerySet[Event],
        days_ahead: int = 30,
    ) -> list[dict[datetime, list[DateTimeRange]]]:
        """Getting primary diagnostic timeslots for one specialist"""
        current_date = datetime_date.today()
        days_until_friday = (4 - current_date.weekday()) % 7  # getting closest friday date
        next_friday = get_date_with_offset(current_date + timedelta(days=days_until_friday))
        self._get_possible_slots(
            start_datetime=next_friday if next_friday.date() != current_date else next_friday + timedelta(days=7),
            days_ahead=days_ahead,
            start_hour=DIAGNOSTICS_WORK_START_HOUR,
            end_hour=DIAGNOSTICS_WORK_END_HOUR,
            days_interval=7,
        )
        self.remove_unavailable_slots(consultations=consultations, holidays=holidays, lessons=lessons, events=events)

        return self._group_slots_by_day()
