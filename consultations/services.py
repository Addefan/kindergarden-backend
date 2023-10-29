import os
from typing import Union, List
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


def get_date_with_offset(date: datetime.date, hours: int, minutes: int = 0) -> datetime:
    """Making datetime from date with given hours and minutes offset"""
    datetime_obj: datetime = datetime.strptime(str(date), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours, minutes=minutes)


class SlotsService:
    def init(self, specialist: Union[Specialist, None], slots: Union[List[DateTimeRange], None] = None):
        self._slots: List[DateTimeRange] = slots or []
        self.specialist: Union[Specialist, None] = specialist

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

    def _get_possible_slots(self, days_ahead: int) -> None:
        """Creating timeslots for given days ahead"""
        week_ahead = DateTimeRange(
            start_datetime=datetime.today() + timedelta(days=1),
            end_datetime=datetime.today() + timedelta(days=days_ahead),
        )

        for day in week_ahead.range(timedelta(days=1)):
            if day.weekday() < 5:
                date = day.date()
                daily_working_range = DateTimeRange(
                    get_date_with_offset(date, WORK_START_HOUR),
                    get_date_with_offset(date, WORK_END_HOUR - 1, minutes=CONSULTATION_DURATION_MINUTES),
                )

                self._create_daily_slots(daily_working_range)

    def _remove_intersecting_slots(self, intersecting_slots: list[DateTimeRange]) -> None:
        """Deleting intersecting slots from slots list"""
        for intersecting_slot in intersecting_slots:
            self._slots.remove(intersecting_slot)

    def _is_slot_intersecting_lunch(self, slot: DateTimeRange) -> bool:
        return (
                LUNCH_START_HOUR <= slot.start_datetime.astimezone(MOSCOW_TZ).hour < LUNCH_END_HOUR
                or LUNCH_START_HOUR < slot.end_datetime.astimezone(MOSCOW_TZ).hour < LUNCH_END_HOUR
        )

    def _is_slot_intersecting_time_bounds(self, slot: DateTimeRange, left_bound: time, right_bound: time) -> bool:
        return (
                left_bound <= slot.start_datetime.time() < right_bound
                or left_bound < slot.end_datetime.time() <= right_bound
        )

    def _get_slots_related_info(
            self, time_bound: datetime = datetime.now(pytz.utc)
    ) -> tuple[QuerySet[Appointment], QuerySet[Holiday], QuerySet[Lesson], QuerySet[Event]]:
        """Getting needed info to remove non-available slots"""
        consultations = Appointment.objects.filter(
            Q(specialist=self.specialist) & Q(start_time__gte=time_bound) & Q(type=AppointmentType.consultation)
        )
        holidays = Holiday.objects.filter(date__gte=time_bound)
        lessons = Lesson.objects.filter(Q(specialist=self.specialist) & Q(start_date__lte=time_bound))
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
            consultations: Union[QuerySet[Appointment], list[Appointment]],
            holidays: Union[QuerySet[Holiday], list[Holiday]],
            lessons: Union[QuerySet[Lesson], list[Lesson]],
            events: Union[QuerySet[Event], list[Event]],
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
            intersecting_slots = [
                slot
                for slot in self._slots
                if self._is_slot_intersecting_time_bounds(slot, lsn.start_time, lsn.finish_time)
            ]
            for isl in intersecting_slots:
                print(isl)
            self._remove_intersecting_slots(intersecting_slots)

        intersecting_slots = [slot for slot in self._slots if self._is_slot_intersecting_lunch(slot)]
        self._remove_intersecting_slots(intersecting_slots)

    def is_any_slot_free(self) -> bool:
        consultations, holidays, lessons, events = self._get_slots_related_info()
        self.remove_unavailable_slots(consultations=consultations, holidays=holidays, lessons=lessons, events=events)

        return len(self._slots) > 0

    def get_specialist_available_slots(
            self,
            consultations: QuerySet[Appointment],
            holidays: QuerySet[Holiday],
            lessons: QuerySet[Lesson],
            events: QuerySet[Event],
            days_ahead: int = 30,
    ) -> list[dict[datetime, list[DateTimeRange]]]:
        """Getting consultation timeslots for one specialist"""
        self._get_possible_slots(days_ahead=days_ahead)
        self.remove_unavailable_slots(consultations=consultations, holidays=holidays, lessons=lessons, events=events)

        return self._group_slots_by_day()
