from datetime import date, timedelta
from typing import Any

from django.shortcuts import reverse
from rest_framework import status

from kindergarten.tests.factories import MenuFactory, DishFactory


def test_get_menu(api_client, auth_kwargs, menu, specialist):
    response = api_client.get(
        reverse("menu-detail", args=(menu.id,)),
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_get_menu_many(api_client, auth_kwargs, admin_user):
    MenuFactory.create_batch(5)
    response = api_client.get(
        reverse("menu-list"),
        **auth_kwargs(admin_user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 5


def test_create_menu(api_client, auth_kwargs, specialist):
    data: dict[str, Any] = {
        "date": date.today().strftime("%Y-%m-%d")
    }
    response = api_client.post(
        reverse("menu-list"), data=data,
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_201_CREATED


def test_delete_menu(api_client, auth_kwargs, menu, specialist):
    response = api_client.delete(
        reverse("menu-detail", args=(menu.id,)),
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_menu_update(api_client, auth_kwargs, menu, specialist):
    data: dict[str, Any] = {
        "date": (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    }
    response = api_client.put(
        reverse("menu-detail", args=(menu.id,)), data=data,
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_menu_parent_unpermitted_action(api_client, auth_kwargs, menu, parent):
    data: dict[str, Any] = {}
    response = api_client.patch(
        reverse("menu-detail", args=(menu.id,)), data=data,
        **auth_kwargs(parent.user)
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_get_dish(api_client, auth_kwargs, dish, specialist):
    response = api_client.get(
        reverse("dishes-detail", args=(dish.id,)),
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_get_dish_many(api_client, auth_kwargs, admin_user):
    DishFactory.create_batch(5)
    response = api_client.get(
        reverse("dishes-list"),
        **auth_kwargs(admin_user)
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 5


def test_create_dish(api_client, auth_kwargs, specialist, menu):
    data: dict[str, Any] = {
        "menu": menu.id,
        "name": "carrot"
    }
    response = api_client.post(
        reverse("dishes-list"), data=data,
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_201_CREATED


def test_delete_dish(api_client, auth_kwargs, dish, specialist):
    response = api_client.delete(
        reverse("dishes-detail", args=(dish.id,)),
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_dish_update(api_client, auth_kwargs, menu, dish, specialist):
    data: dict[str, Any] = {
        "menu": menu.id,
        "name": "carrot"
    }
    response = api_client.put(
        reverse("dishes-detail", args=(dish.id,)), data=data,
        **auth_kwargs(specialist.user)
    )

    assert response.status_code == status.HTTP_200_OK


def test_dish_parent_unpermitted_action(api_client, auth_kwargs, dish, parent):
    data: dict[str, Any] = {}
    response = api_client.patch(
        reverse("dishes-detail", args=(dish.id,)), data=data,
        **auth_kwargs(parent.user)
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
