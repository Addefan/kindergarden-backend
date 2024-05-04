import pytest

from children.models import Child
from factories import GroupFactory, SpecialistFactory, ChildFactory
from kindergarten.models import (
    Lesson,
    EducationalArea,
    GroupTask,
    GroupTaskMark,
    Course,
    CourseEvent,
    CourseEventTask,
    CourseEventTaskMark,
    HomeWork,
    Menu,
    Dish,
    IndividualVisit,
    GroupVisit,
    OrganizedEducationalActivity,
    LessonComment,
)
from kindergarten.tests.factories import (
    EducationalAreaFactory,
    LessonFactory,
    GroupVisitFactory,
    CourseFactory,
    GroupTaskFactory,
    GroupTaskMarkFactory,
    CourseEventFactory,
    CourseEventTaskFactory,
    CourseEventTaskMarkfactory,
    HomeWorkFactory,
    MenuFactory,
    DishFactory,
    IndividualVisitFactory,
    OrganizedEducationalActivityFactory,
    LessonCommentFactory,
)


@pytest.fixture
def group_visit(child) -> GroupVisit:
    return GroupVisitFactory(child=child)


@pytest.fixture
def individual_visit() -> IndividualVisit:
    individual_visit: IndividualVisit = IndividualVisitFactory()
    individual_visit.course_event.course.attenders.add(individual_visit.child)

    return individual_visit


@pytest.fixture
def group_visit_with_specialist(child_with_specialist):
    return GroupVisitFactory(child=child_with_specialist)


@pytest.fixture
def course() -> Course:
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


@pytest.fixture
def course_event() -> CourseEvent:
    return CourseEventFactory()


@pytest.fixture
def course_event_task() -> CourseEventTask:
    return CourseEventTaskFactory()


@pytest.fixture
def course_event_task_mark() -> CourseEventTaskMark:
    return CourseEventTaskMarkfactory()


@pytest.fixture
def homework() -> HomeWork:
    return HomeWorkFactory()


@pytest.fixture
def menu() -> Menu:
    return MenuFactory()


@pytest.fixture
def dish() -> Dish:
    return DishFactory()


@pytest.fixture
def organized_educational_activity() -> OrganizedEducationalActivity:
    return OrganizedEducationalActivityFactory()


@pytest.fixture
def lesson_comment() -> LessonComment:
    return LessonCommentFactory()
