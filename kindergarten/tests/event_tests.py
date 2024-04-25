from datetime import date, timedelta, time

from kindergarten.models import CourseTimetableEvent, Course
from kindergarten.utils import get_course_timetable_events


def test_get_course_timetable_events(specialist):
    course: Course = Course.objects.create(
        title="Test Course",
        description="Test Course Description",
        specialist_id=specialist.id,
        start_date=date.today(),
        finish_date=date.today(),
    )
    CourseTimetableEvent.objects.create(
        course=course,
        weekday=CourseTimetableEvent.Weekday.MONDAY,
        start_time=time(9, 0),
        end_time=time(10, 0),
    ),
    CourseTimetableEvent.objects.create(
        course=course,
        weekday=CourseTimetableEvent.Weekday.WEDNESDAY,
        start_time=time(11, 0),
        end_time=time(12, 0),
    ),

    start_date = date.today()
    finish_date = date.today() + timedelta(days=7)

    events = get_course_timetable_events(course, start_date, finish_date)

    assert len(events) == 2

    event_1, event_2 = events

    assert event_1.start.time() == time(9, 0)
    assert event_1.end.time() == time(10, 0)

    assert event_2.start.time() == time(11, 0)
    assert event_2.end.time() == time(12, 0)
