from datetime import timedelta

import factory
from django.utils import timezone

from factories import UserForSpecialistFactory, ChildFactory
from testing_system.enums import YandexFormResultStatus, NominationChoices
from testing_system.models import Test, Session, Question, Variant, Answer, InterpretationRanges, YandexFormResult


class TestFactory(factory.django.DjangoModelFactory):
    hash = factory.Faker("uuid4")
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


class CommonFactory(factory.django.DjangoModelFactory):
    ind_edu_program_text = factory.Faker("text")
    interpretation_text = factory.Faker("text")


class VariantFactory(CommonFactory):
    question = factory.SubFactory(QuestionFactory)
    text = factory.Faker("text")
    score = factory.Iterator([0, 0.5, 1])
    order = factory.Sequence(lambda n: n)

    class Meta:
        model = Variant


class SessionFactory(CommonFactory):
    test = factory.SubFactory(TestFactory)
    child = factory.SubFactory(ChildFactory)
    started_at = factory.Faker("date_time_this_month", tzinfo=timezone.get_current_timezone())
    ended_at = factory.LazyAttribute(lambda _self: _self.started_at + timedelta(hours=1))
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


class YandexFormAnswerFactory(factory.DictFactory):
    credentials = factory.Faker("name")
    age = factory.Faker("random_int", min=18, max=90)
    city = factory.Faker("city")
    education = factory.Faker("word")
    company = factory.Faker("company")
    address = factory.Faker("address")
    phone = factory.Faker("phone_number")
    email = factory.Faker("email")
    job = factory.Faker("job")
    nomination = factory.Faker("random_element", elements=[nomination for nomination in NominationChoices.values])
    annotations = factory.Faker("url")
    competition_work = factory.Faker("url")
    name = factory.Faker("word")


class YandexFormResultFactory(factory.django.DjangoModelFactory):
    author = factory.Faker("email")
    status = factory.Faker("random_element", elements=[status for status in YandexFormResultStatus.values])
    answers = factory.SubFactory(YandexFormAnswerFactory)

    class Meta:
        model = YandexFormResult
