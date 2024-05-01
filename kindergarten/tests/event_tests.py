from datetime import date, timedelta, time, datetime

from kindergarten.models import CourseTimetableEvent, Course
from kindergarten.utils import get_course_timetable_events


def test_get_course_timetable_events(specialist):
    start: date = datetime.strptime("15.05.2024", "%d.%m.%Y").date()
    finish: date = start + timedelta(days=6)

    course: Course = Course.objects.create(
        title="Test Course",
        description="Test Course Description",
        specialist_id=specialist.id,
        start_date=start,
        finish_date=start + timedelta(days=1),
    )
    CourseTimetableEvent.objects.create(
        course=course,
        weekday=CourseTimetableEvent.Weekday.WEDNESDAY,
        start_time=time(9, 0),
        end_time=time(10, 0),
    )
    CourseTimetableEvent.objects.create(
        course=course,
        weekday=CourseTimetableEvent.Weekday.THURSDAY,
        start_time=time(11, 0),
        end_time=time(12, 0),
    )

    events = get_course_timetable_events(course, start, finish)

    assert len(events) == 2

    event_1, event_2 = events

    assert event_1.start.time() == time(9, 0)
    assert event_1.end.time() == time(10, 0)

    assert event_2.start.time() == time(11, 0)
    assert event_2.end.time() == time(12, 0)
