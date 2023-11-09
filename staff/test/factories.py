import factory.django
from django.utils import timezone

from staff.models import Event


class EventFactory(factory.django.DjangoModelFactory):
    title = factory.Faker("text")
    description = factory.Faker("text")
    started_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    ended_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())

    class Meta:
        model = Event
