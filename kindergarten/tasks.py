from core.celery import app
from kindergarten.models import Course, CourseEvent
from kindergarten.utils import get_course_timetable_events


@app.task
def create_events(course_id: int):
    course = Course.objects.get(id=course_id)
    CourseEvent.objects.filter(course=course).delete()
    events = get_course_timetable_events(course, course.start_date, course.finish_date)
    for event in events:
        CourseEvent.objects.create(course=course, start=event.start, end=event.end)
