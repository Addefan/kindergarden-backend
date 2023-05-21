from django.test import TestCase

from users.models import RegistrationCode


# class ParentRegistrationTest(TestCase):
#
#     def test_correct(self):
#         data = {
#             "email": "kuz.damir.01@gmail.com",
#             "password": "kappa",
#             "first_name": "Test",
#             "last_name": "Test",
#             "patronymic": "Test",
#         }
#         response = self.client.post("/api/v1/auth/signup/", data)
#
#         self.assertEqual(response.status_code, 201)
#         self.assertEqual(response.data['email'], data['email'])
#         self.assertEqual(response.data['role'], 'parent')
#
#     def test_incorrect_email(self):
#         data = {
#             "email": "notemailstring",
#             "password": "kappa",
#             "first_name": "Test",
#             "last_name": "Test",
#             "patronymic": "Test",
#         }
#         response = self.client.post("/api/v1/auth/signup/", data)
#
#         self.assertEqual(response.status_code, 400)
#
#     def test_same_email_twice_errors(self):
#         data = {
#             "email": "kuz.damir.01@gmail.com",
#             "password": "kappa",
#             "first_name": "Test",
#             "last_name": "Test",
#             "patronymic": "Test",
#         }
#
#         self.client.post("/api/v1/auth/signup/", data)
#         response = self.client.post("/api/v1/auth/signup/", data)
#
#         self.assertEqual(response.status_code, 400)
#
#
# class SpecialistRegistrationCheck(TestCase):
#
#     def setUp(self) -> None:
#         self.code = RegistrationCode.objects.create(code="12345")
#
#     def test_correct(self):
#         data = {
#             "email": "kuz.damir.01@gmail.com",
#             "password": "kappa",
#             "first_name": "Test",
#             "last_name": "Test",
#             "patronymic": "Test",
#             "code": self.code.code
#         }
#
#         response = self.client.post("/api/v1/auth/signup/", data)
#         self.assertEqual(response.status_code, 201)
#         self.assertEqual(response.data['email'], data['email'])
#         self.assertEqual(response.data['role'], 'specialist')
#
#     def test_code_used_after_first(self):
#         data = {
#             "email": "kuz.damir.01@gmail.com",
#             "password": "kappa",
#             "first_name": "Test",
#             "last_name": "Test",
#             "patronymic": "Test",
#             "code": self.code.code
#         }
#
#         self.client.post("/api/v1/auth/signup/", data)
#         response = self.client.post("/api/v1/auth/signup/", data)
#         self.assertEqual(response.status_code, 400)
