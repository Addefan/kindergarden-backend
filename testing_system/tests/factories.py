from datetime import timedelta
import factory

from django.utils import timezone

from factories import UserForSpecialistFactory, ChildFactory
from testing_system.models import Test, Session, Question, Variant, Answer, InterpretationRanges


class TestFactory(factory.django.DjangoModelFactory):
    name = factory.Faker("sentence")
    description = factory.Faker("text")
    author = factory.SubFactory(UserForSpecialistFactory)
    is_main = True

    class Meta:
        model = Test


class QuestionFactory(factory.django.DjangoModelFactory):
    test = factory.SubFactory(TestFactory)
    order = factory.Sequence(lambda n: n)
    name = factory.Faker("sentence")
    type = "select"
    is_required = factory.Faker("boolean")

    class Meta:
        model = Question


class VariantFactory(factory.django.DjangoModelFactory):
    question = factory.SubFactory(QuestionFactory)
    text = factory.Faker("text")
    score = factory.Iterator([0, 0.5, 1])
    ind_edu_program_text = factory.Faker("text")
    interpretation_text = factory.Faker("text")
    order = factory.Sequence(lambda n: n)

    class Meta:
        model = Variant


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


class AnswerFactory(factory.django.DjangoModelFactory):
    session = factory.SubFactory(SessionFactory)
    test = factory.SubFactory(TestFactory)
    ind_edu_program_text = factory.Faker("text")

    class Meta:
        model = Answer

    @factory.post_generation
    def variants(self, create, extracted, **kwargs):
        if not create:
            return

        if extracted:
            for variant in extracted:
                self.variants.add(variant)


class InterpretationRangesFactory(factory.django.DjangoModelFactory):
    test = factory.SubFactory(TestFactory)
    interpretation_text = factory.Faker("text")
    score_from = factory.Faker("random_int", min=0, max=30)
    score_to = factory.LazyAttribute(lambda _self: _self.score_from + 5)

    class Meta:
        model = InterpretationRanges
