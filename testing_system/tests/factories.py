from datetime import timedelta
import factory

from django.utils import timezone

from factories import UserForSpecialistFactory, ChildFactory
from testing_system.models import Test, Session


class TestFactory(factory.django.DjangoModelFactory):
    name = factory.Faker("sentence")
    description = factory.Faker("text")
    author = factory.SubFactory(UserForSpecialistFactory)

    class Meta:
        model = Test


class SessionFactory(factory.django.DjangoModelFactory):
    test = factory.SubFactory(TestFactory)
    child = factory.SubFactory(ChildFactory)
    started_at = factory.Faker("date_time_this_month", tzinfo=timezone.get_current_timezone())
    ended_at = factory.LazyAttribute(lambda _self: _self.started_at + timedelta(hours=1))
    interpretation_text = factory.Faker("text")
    ind_edu_program_text = factory.Faker("text")
    score_count = factory.Faker("random_digit")

    class Meta:
        model = Session
