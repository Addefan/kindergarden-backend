import factory
from django.utils import timezone

from children.enums import ApplicationStatus
from children.models import Anamnesis, BirthCertificate, MedicalData, Application
from factories import ChildFactory


class AnamnesisFactory(factory.django.DjangoModelFactory):
    text = factory.Faker("text")
    child = factory.SubFactory(ChildFactory)

    class Meta:
        model = Anamnesis


class BirthCertificateFactory(factory.django.DjangoModelFactory):
    child = factory.SubFactory(ChildFactory)
    series = factory.Faker("random_int")
    number = factory.Faker("random_int")
    received_at = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    emitter = factory.Faker("text")

    class Meta:
        model = BirthCertificate


class MedicalDataFactory(factory.django.DjangoModelFactory):
    child = factory.SubFactory(ChildFactory)
    health_group = factory.Faker("sequence", max_length=32)
    medical_group_for_physical_education = factory.Faker("sequence", max_length=32)
    dispansery = factory.Faker("text")
    allergy = factory.Faker("text")
    past_illnesses = factory.Faker("text")
    injuries_and_operations = factory.Faker("text")
    vaccinations = factory.Faker("text")
    mantoux = factory.Faker("text")
    recommendations = factory.Faker("text")

    class Meta:
        model = MedicalData


class ApplicationFactory(factory.django.DjangoModelFactory):
    child = factory.SubFactory(ChildFactory)
    is_adapted_study = factory.Faker("boolean")
    is_special_environ = factory.Faker("boolean")
    start_study_at = factory.Faker("date")
    status = factory.Faker("random_element", elements=[category for category in ApplicationStatus.values])

    class Meta:
        model = Application
