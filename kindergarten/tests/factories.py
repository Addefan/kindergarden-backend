import factory.django

from factories import SpecialistFactory, GroupFactory, ChildFactory
from kindergarten.models import Lesson, EducationalArea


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
