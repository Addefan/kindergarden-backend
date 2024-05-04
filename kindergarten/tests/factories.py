import factory.django
from factory import faker

from factories import SpecialistFactory, GroupFactory, ChildFactory, UserForSpecialistFactory
from kindergarten.choices import StatusChoices
from kindergarten.models import (
    Lesson,
    EducationalArea,
    GroupVisit,
    Course,
    GroupTask,
    GroupTaskMark,
    CourseEvent,
    CourseEventTask,
    CourseEventTaskMark,
    HomeWork,
    Menu,
    Dish,
    CourseTimetableEvent,
    IndividualVisit,
    OrganizedEducationalActivity,
    LessonComment,
)


class CourseFactory(factory.django.DjangoModelFactory):
    title = factory.Faker("word")
    description = factory.Faker("sentence")
    specialist = factory.SubFactory(SpecialistFactory)
    start_date = factory.Faker("date")
    finish_date = factory.Faker("date")

    @factory.post_generation
    def attenders(self, create, extracted, **kwargs):
        if not create:
            return

        if extracted:
            for attender in extracted:
                self.attenders.add(attender)

    class Meta:
        model = Course


class GroupVisitFactory(factory.django.DjangoModelFactory):
    child = factory.SubFactory(ChildFactory)
    date = factory.LazyAttribute(lambda _self: _self.child.group.created_at)
    status = faker.Faker("enum", enum_cls=StatusChoices)
    reasons = factory.Faker("word")

    class Meta:
        model = GroupVisit


class EducationalAreaFactory(factory.django.DjangoModelFactory):
    title = factory.Faker("sentence")

    class Meta:
        model = EducationalArea


class LessonFactory(factory.django.DjangoModelFactory):
    title = factory.Faker("word")
    description = factory.Faker("sentence")
    specialist = factory.SubFactory(SpecialistFactory)
    is_individual = factory.Faker("pybool")
    group = factory.LazyAttribute(lambda x: GroupFactory() if not x.is_individual else None)
    child = factory.LazyAttribute(lambda x: ChildFactory() if x.is_individual else None)
    start_date = factory.Faker("date")
    start_time = factory.Faker("time")
    finish_time = factory.Faker("time")
    educational_area = factory.SubFactory(EducationalAreaFactory)

    class Meta:
        model = Lesson


class GroupTaskFactory(factory.django.DjangoModelFactory):
    group = factory.SubFactory(GroupFactory)
    date = factory.Faker("date")
    title = factory.Faker("word")
    description = factory.Faker("sentence")
    assignee = factory.SubFactory(SpecialistFactory)

    class Meta:
        model = GroupTask


class GroupTaskMarkFactory(factory.django.DjangoModelFactory):
    task = factory.SubFactory(GroupTaskFactory)
    mark = factory.Faker("pyint", min_value=1, max_value=5)
    commentary = factory.Faker("sentence")
    child = factory.SubFactory(ChildFactory)
    assignee = factory.SubFactory(UserForSpecialistFactory)
    assigned_at = factory.Faker("date")

    class Meta:
        model = GroupTaskMark


class CourseEventFactory(factory.django.DjangoModelFactory):
    course = factory.SubFactory(CourseFactory)
    start = factory.Faker("date_time")
    end = factory.Faker("date_time")

    class Meta:
        model = CourseEvent


class CourseEventTaskFactory(factory.django.DjangoModelFactory):
    course_event = factory.SubFactory(CourseEventFactory)
    title = factory.Faker("word")
    description = factory.Faker("sentence")
    assigned_at = factory.Faker("date")
    updated_at = factory.Faker("date")

    class Meta:
        model = CourseEventTask


class CourseEventTaskMarkfactory(factory.django.DjangoModelFactory):
    task = factory.SubFactory(CourseEventTaskFactory)
    mark = factory.Faker("pyint", min_value=1, max_value=5)
    commentary = factory.Faker("sentence")
    assignee = factory.SubFactory(UserForSpecialistFactory)
    child = factory.SubFactory(ChildFactory)
    assigned_at = factory.Faker("date")

    class Meta:
        model = CourseEventTaskMark


class HomeWorkFactory(factory.django.DjangoModelFactory):
    lesson = factory.SubFactory(LessonFactory)
    title = factory.Faker("word")
    description = factory.Faker("sentence")

    class Meta:
        model = HomeWork


class MenuFactory(factory.django.DjangoModelFactory):
    date = factory.Faker("date")

    class Meta:
        model = Menu


class DishFactory(factory.django.DjangoModelFactory):
    name = factory.Faker("sentence")
    menu = factory.SubFactory(MenuFactory)

    class Meta:
        model = Dish


class CourseTimetableEventFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CourseTimetableEvent


class IndividualVisitFactory(factory.django.DjangoModelFactory):
    child = factory.SubFactory(ChildFactory)
    course_event = factory.SubFactory(CourseEventFactory)
    status = faker.Faker("enum", enum_cls=StatusChoices)

    class Meta:
        model = IndividualVisit


class OrganizedEducationalActivityFactory(factory.django.DjangoModelFactory):
    title = factory.Faker("word")
    theme = factory.Faker("sentence")
    purpose = factory.Faker("sentence")
    lesson = factory.SubFactory(LessonFactory)

    class Meta:
        model = OrganizedEducationalActivity


class LessonCommentFactory(factory.django.DjangoModelFactory):
    lesson = factory.SubFactory(LessonFactory)
    creator = factory.SubFactory(SpecialistFactory)
    text = factory.Faker("sentence")
    is_internal = True

    class Meta:
        model = LessonComment
