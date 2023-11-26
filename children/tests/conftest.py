import pytest

from children.tests.factories import AnamnesisFactory, ApplicationFactory, BirthCertificateFactory, MedicalDataFactory


@pytest.fixture
def anamnesis(child):
    return AnamnesisFactory(child=child)


@pytest.fixture
def birth_certificate(child):
    return BirthCertificateFactory(child=child)


@pytest.fixture
def medical_data(child):
    return MedicalDataFactory(child=child)


@pytest.fixture
def application(child):
    return ApplicationFactory(child=child)
