from datetime import datetime, date, timedelta
from typing import List, MutableMapping, Union

from icalendar import Calendar, Event
from icalevents import icalparser
from icalevents.icalparser import Event as iEvent

from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel

days_map = {
    0: "MO",
    1: "TU",
    2: "WE",
    3: "TH",
    4: "FR",
    5: "SA",
    6: "SU",
}

EXCLUDED = ["id", "vbmapp_id"]

VBMAPP_THIRD_LEVEL_HIGHEST_SCORE = 65
VBMAPP_SECOND_LEVEL_HIGHEST_SCORE = 55
VBMAPP_FIRST_LEVEL_HIGHEST_SCORE = 45


def get_course_timetable_events(course, start_date: date, finish_date: date) -> List[iEvent]:
    finish_date += timedelta(days=1)
    calendar = Calendar()
    for timetable_event in course.coursetimetableevent_set.all():
        event = Event()
        event.add("dtstart", datetime.combine(start_date, timetable_event.start_time))
        event.add("dtend", datetime.combine(start_date, timetable_event.end_time))
        event.add("dtstamp", datetime.combine(start_date, timetable_event.start_time))
        event.add("rrule", {"freq": "weekly", "byday": days_map.get(int(timetable_event.weekday)), "interval": "1"})
        calendar.add_component(event)

    return icalparser.parse_events(calendar.to_ical().decode(), start_date, finish_date)


def calculate_vbmapp_metric(instance: VBMAPP, first_val, second_val, third_val):
    second_level_points = instance.vbmappsecondlevel.points
    third_level_points = instance.vbmappthirdlevel.points

    if third_level_points >= 0.7 * VBMAPP_THIRD_LEVEL_HIGHEST_SCORE:
        return third_val

    if second_level_points >= 0.7 * VBMAPP_SECOND_LEVEL_HIGHEST_SCORE:
        return second_val

    return first_val


def calculate_vbmapp_columns_points(
    results: MutableMapping, vbmapp_level: Union[VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel]
):
    for field in (i.attname for i in vbmapp_level._meta.fields):
        if field in EXCLUDED:
            continue

        results[field] = results.get(field, 0) + bin(getattr(vbmapp_level, field, 0)).count("1") / 2
