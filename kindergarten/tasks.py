from core.celery import app
from kindergarten.models import Course, CourseEvent


@app.task
def create_events(events: list, course: Course):
    CourseEvent.objects.filter(course=course).delete()
    for event in events:
        CourseEvent.objects.create(course=course,start=event.start, end=event.end)
