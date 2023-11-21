import factory.django

from management.models import Holiday


class HolidayFactory(factory.django.DjangoModelFactory):
    date = factory.Faker("date")
    description = factory.Faker("sentence")

    class Meta:
        model = Holiday
