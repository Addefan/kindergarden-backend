import pytest

from kindergarten.tests.factories import EducationalAreaFactory, LessonFactory
from kindergarten.models import Lesson, EducationalArea


@pytest.fixture
def educational_area() -> EducationalArea:
    return EducationalAreaFactory(
        title="test_educational_area"
    )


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
