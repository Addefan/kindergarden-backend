from django.test import TestCase
from users.models import BaseUser
from django.urls import reverse


class UserTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        print("setUpTestData: Run once to set up non-modified data for all class methods.")

    def setUp(self):
        self.password = 'pbkdf2_sha256$100000$zo6HHoLMYsI1$yPEzQtxdGJQzq/XuBBv1aItPld1QTswLUWiV3rmjqfk='
        self.url = 'http://127.0.0.1:8000/api/v1'
        self.test_parent = BaseUser.objects.create(email='test_parent@gmail.com', username='Parent', first_name='Pa',
                                                   last_name='Re', is_email_confirmed=True, patronymic='Nt',
                                                   role='parent',
                                                   password=self.password)
        self.test_parent.save()

        self.test_specialist = BaseUser.objects.create(email='test_specialist@gmail.com', username='Specialist',
                                                       first_name='Spe', last_name='Cia', is_email_confirmed=True,
                                                       patronymic='list', role='specialist',
                                                       password=self.password)
        self.test_specialist.save()

        self.test_superuser = BaseUser.objects.create(email='test_superuser@gmail.com', username='Superuser',
                                                      first_name='Supe', last_name='Ru', is_email_confirmed=True,
                                                      patronymic='Ser', role='superuser',
                                                      password=self.password)
        self.test_superuser.save()

        # Parent
        result_parent = self.client.post(self.url + "/auth/login/", data={
                "email": 'test_parent@gmail.com',
                "password": 'qwerty123'
            },  content_type='application/json')
        self.parent_token = result_parent.json()['token']
        print(f"{self.parent_token}: Parent's token")

        # Specialist
        result_specialist = self.client.post(self.url + "/auth/login/", data={
            "email": 'test_specialist@gmail.com',
            "password": 'qwerty123'
        }, content_type='application/json')
        self.specialist_token = result_specialist.json()['token']
        print(f"{self.specialist_token}: Specialist's token")

        # SuperUser
        result_superuser = self.client.post(self.url + "/auth/login/", data={
            "email": 'test_superuser@gmail.com',
            "password": 'qwerty123'
        }, content_type='application/json')
        self.superuser_token = result_superuser.json()['token']
        print(f"{self.superuser_token}: SuperUser's token")

        print("setUp: Run once for every test method to setup clean data.")

    def test_login_user(self):
        self.test_parent = BaseUser.objects.create(email='test_user@gmail.com', username='User', first_name='U',
                                                   last_name='Se', is_email_confirmed=True, patronymic='R',
                                                   role='parent',
                                                   password=self.password)
        self.test_parent.save()

        result = self.client.post(self.url + "/auth/login/", data={
            "email": 'test_user@gmail.com',
            "password": 'qwerty123'
        }, content_type='application/json')
        token = result.json()['token']
        self.assertEqual(bool(token), True)

    def test_get_profile_info(self):
        parent_resp = self.client.get(reverse("profile_info"),
                                      **{"HTTP_AUTHORIZATION": f"Token {self.parent_token}"},
                                      content_type='application/json')
        specialist_resp = self.client.get(reverse("profile_info"),
                                          **{"HTTP_AUTHORIZATION": f"Token {self.specialist_token}"},
                                          content_type='application/json')
        superuser_resp = self.client.get(reverse("profile_info"),
                                         **{"HTTP_AUTHORIZATION": f"Token {self.superuser_token}"},
                                         content_type='application/json')
        self.assertEqual(parent_resp.status_code, 200)
        self.assertEqual(specialist_resp.status_code, 200)
        self.assertEqual(superuser_resp.status_code, 200)

    def test_specialist_info(self):
        specialist_resp_get = self.client.get(self.url + "/profile/specialist",
                                              **{"HTTP_AUTHORIZATION": f"Token {self.specialist_token}"},
                                              content_type='application/json')

        specialist_resp_post = self.client.post(self.url + "/profile/specialist",
                                                **{"HTTP_AUTHORIZATION": f"Token {self.specialist_token}"},
                                                data={'username': 'NewSpecialist'},
                                                content_type='application/json')

        specialist_resp_patch = self.client.patch(self.url + "/profile/specialist",
                                                  **{"HTTP_AUTHORIZATION": f"Token {self.specialist_token}"},
                                                  content_type='application/json')

        self.assertEqual(specialist_resp_get.status_code, 301)
        self.assertEqual(specialist_resp_post.status_code, 301)
        self.assertEqual(specialist_resp_patch.status_code, 301)

    def test_specialist_timetable(self):
        specialist_resp_get = self.client.get(self.url + "/profile/specialist/timetable",
                                              **{"HTTP_AUTHORIZATION": f"Token {self.specialist_token}"},
                                              content_type='application/json')
        print(specialist_resp_get)
        self.assertEqual(specialist_resp_get.status_code, 301)

    def test_specialist_timetable_export(self):
        specialist_resp_get = self.client.get(self.url + "/profile/specialist/timetable/export",
                                              **{"HTTP_AUTHORIZATION": f"Token {self.specialist_token}"},
                                              content_type='application/json')
        print(specialist_resp_get)
        self.assertEqual(specialist_resp_get.status_code, 301)
