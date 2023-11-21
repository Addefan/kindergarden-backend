import factory.django

from consultations.models import Appointment
from factories import SpecialistFactory


class AppointmentFactory(factory.django.DjangoModelFactory):
    full_name = factory.Faker("name")
    phone_number = "+79999999999"
    email = factory.Faker("email")
    child_age = factory.Iterator(range(1, 6))
    specialist = factory.SubFactory(SpecialistFactory)

    class Meta:
        model = Appointment
