from datetime import datetime, timedelta
from urllib.parse import urlencode

from django.urls import reverse
from faker import Faker
from rest_framework import status

from children.models import Anamnesis, BirthCertificate, MedicalData
from core.tests import BaseTestViewSet
from factories import ChildFactory, SpecialistFactory
from kindergarten.tests.factories import GroupVisitFactory


class TestChildViewSet(BaseTestViewSet):
    def test_list_children(self, api_client, auth_kwargs, child):
        self.base_test_list(api_client, auth_kwargs(child.user), reverse("children-list"))

    def test_get_child(self, api_client, auth_kwargs, child):
        GroupVisitFactory.create(child=child)
        response = api_client.get(reverse("children-detail", kwargs={"pk": child.id}), **auth_kwargs(child.user))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == child.id
        assert response.json()["group_truancies"] == 1

    def test_create_child(self, api_client, auth_kwargs, user_parent):
        data = {"user": user_parent.id, "first_name": "First name", "last_name": "Last name"}
        self.base_test_create(api_client, auth_kwargs(user_parent), reverse("children-list"), data)

    def test_update_child(self, api_client, auth_kwargs, child):
        data_update = {"user": child.user.id, "first_name": "New name", "last_name": "Last name"}

        self.base_test_update(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
            child,
            data_update,
            "first_name",
        )

    def test_partial_update_child(self, api_client, auth_kwargs, child):
        data = {"last_name": "Name Last"}
        self.base_test_partial_update(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
            child,
            data,
            "last_name",
        )

    def test_destroy_child(self, api_client, auth_kwargs, child):
        self.base_test_destroy(
            api_client,
            auth_kwargs(child.user),
            reverse("children-detail", kwargs={"pk": child.id}),
        )

    def test_specialist_has_access_to_own_child(self, api_client, auth_kwargs, specialist_with_not_empty_group):
        response = api_client.get(reverse("children-list"), **auth_kwargs(specialist_with_not_empty_group.user))

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) > 0

    def test_specialist_has_no_access_to_other_child(self, api_client, auth_kwargs, child):
        specialist = SpecialistFactory()
        response = api_client.get(reverse("children-list"), **auth_kwargs(specialist.user))

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 0


def base_get_child_info(api_client, auth_kwargs, url, parameter, field):
    response = api_client.get(url, **auth_kwargs)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()[field] == getattr(parameter, field)


def base_create_child_info(api_client, auth_kwargs, url, data, model):
    response = api_client.put(url, data=data, **auth_kwargs)

    assert response.status_code == status.HTTP_200_OK
    assert model.count() == 1


def base_update_child_info(api_client, auth_kwargs, url, data, parameter, field):
    response = api_client.put(url, data=data, **auth_kwargs)

    assert response.status_code == status.HTTP_200_OK
    parameter.refresh_from_db()
    assert response.json()[field] == data[field]


def test_get_child_anamnesis(api_client, auth_kwargs, anamnesis):
    base_get_child_info(
        api_client,
        auth_kwargs(anamnesis.child.user),
        reverse("children-anamnesis", args=(anamnesis.child.id,)),
        anamnesis,
        "text",
    )


def test_create_child_anamnesis(api_client, auth_kwargs, child):
    data = {"text": Faker().text()}
    base_create_child_info(
        api_client, auth_kwargs(child.user), reverse("children-anamnesis", args=(child.id,)), data, Anamnesis.objects
    )


def test_update_child_anamnesis(api_client, auth_kwargs, anamnesis):
    new_anamnesis_text = Faker().text()
    base_update_child_info(
        api_client,
        auth_kwargs(anamnesis.child.user),
        reverse("children-anamnesis", args=(anamnesis.child.id,)),
        data={"text": new_anamnesis_text},
        parameter=anamnesis,
        field="text",
    )


def test_get_child_birth_certificate(api_client, auth_kwargs, birth_certificate):
    base_get_child_info(
        api_client,
        auth_kwargs(birth_certificate.child.user),
        reverse("children-birth-certificate", args=(birth_certificate.child.id,)),
        birth_certificate,
        "emitter",
    )


def test_create_child_birth_certificate(api_client, auth_kwargs, child):
    data = {"series": 11, "number": 22, "received_at": datetime.today().strftime("%Y-%m-%d"), "emitter": Faker().text()}
    base_create_child_info(
        api_client,
        auth_kwargs(child.user),
        reverse("children-birth-certificate", args=(child.id,)),
        data,
        BirthCertificate.objects,
    )


def test_update_child_birth_certificate(api_client, auth_kwargs, birth_certificate):
    new_birth_certificate_emitter = Faker().text()
    base_update_child_info(
        api_client,
        auth_kwargs(birth_certificate.child.user),
        reverse("children-birth-certificate", args=(birth_certificate.child.id,)),
        data={"emitter": new_birth_certificate_emitter},
        parameter=birth_certificate,
        field="emitter",
    )


def test_get_child_medical_data(api_client, auth_kwargs, medical_data):
    base_get_child_info(
        api_client,
        auth_kwargs(medical_data.child.user),
        reverse("children-medical-data", args=(medical_data.child.id,)),
        medical_data,
        "health_group",
    )


def test_create_child_medical_data(api_client, auth_kwargs, child):
    data = {
        "health_group": Faker().name(),
        "medical_group_for_physical_education": Faker().name(),
        "dispansery": Faker().text(),
        "allergy": Faker().text(),
        "past_illnesses": Faker().text(),
        "injuries_and_operations": Faker().text(),
        "vaccinations": Faker().text(),
        "mantoux": Faker().text(),
        "recommendations": Faker().text(),
    }
    base_create_child_info(
        api_client,
        auth_kwargs(child.user),
        reverse("children-medical-data", args=(child.id,)),
        data,
        MedicalData.objects,
    )


def test_update_child_medical_data(api_client, auth_kwargs, medical_data):
    new_health_group = Faker().name()
    base_update_child_info(
        api_client,
        auth_kwargs(medical_data.child.user),
        reverse("children-medical-data", args=(medical_data.child.id,)),
        data={"health_group": new_health_group},
        parameter=medical_data,
        field="health_group",
    )


def test_search_child(api_client, auth_kwargs, child):
    url = f"{reverse('children_search-list')}?id={child.id}"
    response = api_client.get(url, **auth_kwargs(child.user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["results"]["children"][0]["id"] == child.id


def test_search_child_with_date_parameter(api_client, auth_kwargs, child):
    today = datetime.today()
    for i in range(3):
        GroupVisitFactory.create(child=child, date=today - timedelta(days=i))

    query_params = {"date__year": today.strftime("%Y"), "date__month": today.strftime("%m")}
    url = reverse("children_search-list") + "?" + urlencode(query_params)
    response = api_client.get(url, **auth_kwargs(child.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()["results"]["children"][0]["group_visits"]) > 0


def test_specialist_search_own_child(api_client, auth_kwargs, specialist_with_not_empty_group):
    child = specialist_with_not_empty_group.group_set.all()[0].child_set.all()[0]
    response = api_client.get(
        f"{reverse('children_search-list')}?id={child.id}", **auth_kwargs(specialist_with_not_empty_group.user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()["results"]["children"]) > 0


def test_specialist_cannot_search_other_child(api_client, auth_kwargs, specialist_with_not_empty_group):
    child = specialist_with_not_empty_group.group_set.all()[0].child_set.all()[0]
    specialist = SpecialistFactory()
    response = api_client.get(f"{reverse('children_search-list')}?id={child.id}", **auth_kwargs(specialist.user))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()["results"]["children"]) == 0


def test_count_children(api_client, auth_kwargs, user_for_specialist_creation):
    children_count = 3
    ChildFactory.create_batch(children_count)
    response = api_client.get(reverse("count_children"), **auth_kwargs(user_for_specialist_creation))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["children_count"] == children_count
