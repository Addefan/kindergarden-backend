import random
import string

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APITestCase

from users.models import BaseUser


class CreateUserTest(APITestCase):
    """
    Test class used for correct user creation
    """
    @staticmethod
    def response_is_correct(data: dict, response: Response) -> bool:
        """
        Checks whether response is build correctly by given data
        :param data: Data which was used in user creating
        :type data: dict
        :param response: Response which was given back by web-server
        :type response: Response
        :return: True if built correctly, False if not
        :rtype: bool
        """
        try:
            assert response.data['email'] == data['email']
            assert response.data['first_name'] == data['first_name']
            assert response.data['last_name'] == data['last_name']
            assert response.data['patronymic'] == data['patronymic']
            return True
        except AssertionError:
            return False

    def test_create(self) -> None:
        """
        Ensure that we create a one new and correct BaseUser object.
        """
        url = reverse('users-list')
        count = get_user_model().objects.count()
        data = {
            "email": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)) + "@gmail.com",
            "password": "qwerty123",
            "first_name": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
            "last_name": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
            "patronymic": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(count + 1, get_user_model().objects.count())
        self.assertTrue(get_user_model().objects.get(email=data['email']).check_password(data['password']))

    def test_create_respone(self) -> None:
        """
        Ensure that we return correct response
        """
        url = reverse('users-list')
        count = get_user_model().objects.count()
        data = {
            "email": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)) + "@gmail.com",
            "password": "qwerty123",
            "first_name": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
            "last_name": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
            "patronymic": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
        }
        response = self.client.post(url, data, format="json")
        self.assertTrue(self.response_is_correct(data, response))

    def test_create_fails_on_bad_email(self) -> None:
        """
        Ensure that create fails on not like email string
        """
        url = reverse('users-list')
        count = get_user_model().objects.count()
        data = {
            "email": "aaa",
            "password": "qwerty123",
            "first_name": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
            "last_name": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
            "patronymic": "".join(random.choices(string.ascii_lowercase + string.digits, k=10)),
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginUserTest(APITestCase):
    """
    Test class used for testing user correct authentication
    """
    def setUp(self) -> None:
        self.user = BaseUser.objects.create_user(
            username="user",
            email="kuz.damir.01@gmail.com",
            password="qwerty123",
            first_name="Дамир",
            last_name="Кузоватов"
        )

    def test_login_success(self) -> None:
        """
        Ensure that login succeeds on correct credentials
        """
        url = reverse('users-login')
        data = {
            "email": "kuz.damir.01@gmail.com",
            "password": "qwerty123",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_login_fails_on_password(self) -> None:
        """
        Ensure that login fails when passing correct email, but incorrect password
        """
        url = reverse('users-login')
        data = {
            "email": "kuz.damir.01@gmail.com",
            "password": "qwerty12",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_fails_on_email(self) -> None:
        """
        Ensure that login fails when passing incorrect email
        """
        url = reverse('users-login')
        data = {
            "email": "a@gmail.com",
            "password": "qwerty123",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_fails_on_email_is_not_valid(self) -> None:
        """
        Ensure that login fails when passing not like email string
        """
        url = reverse('users-login')
        data = {
            "email": "aaaaaa",
            "password": "qwerty123",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
