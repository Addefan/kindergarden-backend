from datetime import date, timedelta, time, datetime

from django.urls import reverse
from rest_framework import status

from kindergarten.models import CourseTimetableEvent, Course, CourseEvent
from kindergarten.tests.factories import CourseEventFactory, CourseFactory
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


def test_retrieve_course_timetable_events(api_client, auth_kwargs, specialist):
    today = datetime.now()
    yesterday = today - timedelta(days=2)
    course: Course = CourseFactory(start_date=yesterday.date(), finish_date=today.date())
    CourseEventFactory.create_batch(5, course=course, start=yesterday, end=today)

    response_without_dates = api_client.get(
        f"{reverse('course_timetable_events', args=(course.id,))}", **auth_kwargs(specialist.user)
    )
    response_with_dates = api_client.get(
        f"{reverse('course_timetable_events', args=(course.id,))}"
        f"?start_date={(yesterday - timedelta(days=1)).strftime('%Y-%m-%d')}"
        f"&finish_date={(today + timedelta(days=1)).strftime('%Y-%m-%d')}",
        **auth_kwargs(specialist.user),
    )
    response_incorrect = api_client.get(
        f"{reverse('course_timetable_events', args=(9999,))}?", **auth_kwargs(specialist.user)
    )

    assert response_without_dates.status_code == status.HTTP_200_OK
    assert response_with_dates.status_code == status.HTTP_200_OK
    assert len(response_with_dates.json()) == 5
    assert response_incorrect.status_code == status.HTTP_404_NOT_FOUND


def test_retrieve_course_timetable_events_incorrect_date_parse(api_client, auth_kwargs, specialist, course):
    response_start = api_client.get(
        f"{reverse('course_timetable_events', args=(course.id,))}?start_date=incorrect", **auth_kwargs(specialist.user)
    )
    response_finish = api_client.get(
        f"{reverse('course_timetable_events', args=(course.id,))}?finish_date=incorrect", **auth_kwargs(specialist.user)
    )

    assert response_start.status_code == status.HTTP_400_BAD_REQUEST
    assert response_finish.status_code == status.HTTP_400_BAD_REQUEST


def test_specialist_retrieve_course_events(api_client, auth_kwargs, course_event):
    response = api_client.get(f"{reverse('course-events-list')}", **auth_kwargs(course_event.course.specialist.user))
    response_individual = api_client.get(
        f"{reverse('course-events-list')}?individual=true", **auth_kwargs(course_event.course.specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert response_individual.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_superuser_retrieve_course_events(api_client, auth_kwargs, course_event, superuser):
    response = api_client.get(f"{reverse('course-events-list')}", **auth_kwargs(superuser))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1


def test_parent_retrieve_course_events(api_client, auth_kwargs, course_event, course, child):
    course_event.course.attenders.add(child)
    response = api_client.get(f"{reverse('course-events-list')}", **auth_kwargs(child.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json().get("results")) == 1
