import factory

from children.models import Child
from kindergarten.models import Group
from staff.models import Specialist
from users.enums import BaseUserRole
from users.models import BaseUser


class AbstractUserFactory(factory.django.DjangoModelFactory):
    email = factory.Faker("email")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_email_confirmed = True

    class Meta:
        abstract = True


class UserForSpecialistFactory(AbstractUserFactory):
    role = BaseUserRole.SPECIALIST

    class Meta:
        model = BaseUser


class SuperUserFactory(AbstractUserFactory):
    role = BaseUserRole.SUPERUSER

    class Meta:
        model = BaseUser


class GroupFactory(factory.django.DjangoModelFactory):
    name = factory.Faker("sentence")

    @factory.post_generation
    def child_set(self, create, extracted, **kwargs):
        if not create:
            return

        if extracted:
            for child in extracted:
                child.group = self
                child.save()

    class Meta:
        model = Group


class ParentFactory(factory.django.DjangoModelFactory):
    email = factory.Faker("email")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_email_confirmed = True
    role = "parent"

    class Meta:
        model = BaseUser


class ChildFactory(factory.django.DjangoModelFactory):
    group = factory.SubFactory(GroupFactory)
    user = factory.SubFactory(ParentFactory)
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")

    class Meta:
        model = Child


class SpecialistFactory(factory.django.DjangoModelFactory):
    user = factory.SubFactory(UserForSpecialistFactory)
    position = factory.Faker("job")

    class Meta:
        model = Specialist
