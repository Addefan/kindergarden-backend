import factory.fuzzy
from django.utils import timezone

from factories import ParentFactory
from parents.models import Passport


class PassportFactory(factory.django.DjangoModelFactory):
    parent = factory.SubFactory(ParentFactory)
    series = factory.fuzzy.FuzzyText(length=4)
    number = factory.fuzzy.FuzzyText(length=6)
    received_at = factory.Faker("date")
    emitter = factory.Faker("sentence")
    emitter_unit_code = factory.fuzzy.FuzzyText(length=7)

    class Meta:
        model = Passport
