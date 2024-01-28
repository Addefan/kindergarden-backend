import factory
from django.utils import timezone
from factory import faker

from children.models import Child
from kindergarten.models import Group
from parents.models import Parent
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


class SupervisorFactory(AbstractUserFactory):
    role = BaseUserRole.SUPERVISOR

    class Meta:
        model = BaseUser


class UserParentFactory(AbstractUserFactory):
    role = BaseUserRole.PARENT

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

    @factory.post_generation
    def specialists(self, create, extracted, **kwargs):
        if not create:
            return

        if extracted:
            self.specialists.add(extracted)

    class Meta:
        model = Group


class ChildFactory(factory.django.DjangoModelFactory):
    group = factory.SubFactory(GroupFactory)
    user = factory.SubFactory(UserParentFactory)
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")

    class Meta:
        model = Child


class SpecialistFactory(factory.django.DjangoModelFactory):
    user = factory.SubFactory(UserForSpecialistFactory)
    position = factory.Faker("job")

    class Meta:
        model = Specialist


class ParentFactory(factory.django.DjangoModelFactory):
    user = factory.SubFactory(UserParentFactory)
    first_name = faker.Faker("first_name")
    last_name = faker.Faker("last_name")
    role = faker.Faker("enum", enum_cls=Parent.Role)
    work_position = faker.Faker("job")
    phone = "+79800987890"
    work_company = faker.Faker("company")
    address_official = faker.Faker("address")
    address_real = faker.Faker("address")
    created_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    updated_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    is_confirmed = True

    class Meta:
        model = Parent
