from datetime import datetime, date, timedelta
from typing import List

from icalendar import Calendar, Event
from icalevents import icalparser
from icalevents.icalparser import Event as iEvent

from kindergarten.models import Course

days_map = {
    0: "MO",
    1: "TU",
    2: "WE",
    3: "TH",
    4: "FR",
    5: "SA",
    6: "SU",
}


def get_course_timetable_events(course: Course, start_date: date, finish_date: date) -> List[iEvent]:
    finish_date += timedelta(days=1)
    calendar = Calendar()
    for timetable_event in course.timetable_events.all():
        event = Event()
        event.add("dtstart", datetime.combine(start_date, timetable_event.start_time))
        event.add("dtend", datetime.combine(start_date, timetable_event.end_time))
        event.add("dtstamp", datetime.combine(start_date, timetable_event.start_time))
        event.add("rrule", {"freq": "weekly", "byday": days_map.get(int(timetable_event.weekday)), "interval": "1"})
        calendar.add_component(event)

    return icalparser.parse_events(calendar.to_ical().decode(), start_date, finish_date)
