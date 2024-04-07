import pytest

from factories import GroupFactory, SpecialistFactory
from kindergarten.models import Lesson, EducationalArea, GroupTask, GroupTaskMark
from kindergarten.tests.factories import EducationalAreaFactory, LessonFactory, GroupVisitFactory, CourseFactory, \
    GroupTaskFactory, GroupTaskMarkFactory


@pytest.fixture
def group_visit(child):
    return GroupVisitFactory(child=child)


@pytest.fixture
def group_visit_with_specialist(child_with_specialist):
    return GroupVisitFactory(child=child_with_specialist)


@pytest.fixture
def course():
    return CourseFactory()


@pytest.fixture
def educational_area() -> EducationalArea:
    return EducationalAreaFactory(title="test_educational_area")


@pytest.fixture
def lesson(educational_area, specialist, child) -> Lesson:
    return LessonFactory(
        title="ypok",
        description="test",
        specialist=specialist,
        is_individual=True,
        group=None,
        child=child,
        start_date="2023-12-12",
        start_time="15:00:00",
        finish_time="16:00:00",
        educational_area=educational_area,
    )


@pytest.fixture
def group_task() -> GroupTask:
    specialist = SpecialistFactory()
    group = GroupFactory(specialists=specialist)

    return GroupTaskFactory(group=group, assignee=specialist)


@pytest.fixture
def group_task_mark() -> GroupTaskMark:
    return GroupTaskMarkFactory()
