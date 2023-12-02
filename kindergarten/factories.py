import factory

from factories import ChildFactory
from kindergarten.models import GroupVisit


class GroupVisitFactory(factory.django.DjangoModelFactory):
    child = factory.SubFactory(ChildFactory)
    date = factory.Faker("date_this_month")
    status = factory.Faker("random_letter")

    class Meta:
        model = GroupVisit
