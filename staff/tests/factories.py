import factory.django
from django.utils import timezone

from factories import SpecialistFactory
from staff.choices import CategoryChoices
from staff.models import Event, PedagogicalCertification


class EventFactory(factory.django.DjangoModelFactory):
    title = factory.Faker("text")
    description = factory.Faker("text")
    started_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    ended_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    specialist = factory.SubFactory(SpecialistFactory)

    class Meta:
        model = Event


class PedagogicalCertificationFactory(factory.django.DjangoModelFactory):
    specialist = factory.SubFactory(SpecialistFactory)
    year = factory.Faker("pyint")
    category = factory.Faker("random_element", elements=[category for category in CategoryChoices.values])

    class Meta:
        model = PedagogicalCertification
