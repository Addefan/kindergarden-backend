from django.test import TestCase
from notifications.models import Notification
from users.models import BaseUser
from django.urls import reverse


class NotificationTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        print("setUpTestData: Run once to set up non-modified data for all class methods.")
        pass

    def setUp(self):
        self.password = 'pbkdf2_sha256$100000$zo6HHoLMYsI1$yPEzQtxdGJQzq/XuBBv1aItPld1QTswLUWiV3rmjqfk='
        self.url = 'http://127.0.0.1:8000/api/v1'

        self.test_parent = BaseUser.objects.create(email='test_parent@gmail.com', username='Parent', first_name='Pa',
                                                   last_name='Re', is_email_confirmed=True, patronymic='Nt',
                                                   role='parent',
                                                   password=self.password)
        self.test_parent.save()

        result_parent = self.client.post(self.url + "/auth/login/", data={
            "email": 'test_parent@gmail.com',
            "password": 'qwerty123'
        }, content_type='application/json')
        self.parent_token = result_parent.json()['token']
        print(f"{self.parent_token}: Parent's token")
        self.user_id = self.test_parent.id
        self.notification_data = {'user_id': self.user_id,
                                  'title': 'title',
                                  'text': 'text',
                                  'link': "4",
                                  'is_read': False}
        print("setUp: Run once for every test method to setup clean data.")

    def test_update_notification_list(self):
        resp = self.client.get(reverse("get_notifications", kwargs={'user_id': self.user_id}),
                               data={'is_read': '0'})
        self.assertEqual(resp.status_code, 200)

    def test_update_archive_notification_list(self):
        resp = self.client.get(reverse("get_notifications", kwargs={'user_id': self.user_id}),
                               data={'is_read': '1'})
        self.assertEqual(resp.status_code, 200)

    def test_delete_notification(self):
        test_notification = Notification.objects.create(user_id=self.user_id, title="title", text='text',
                                                        link="https://",
                                                        is_read=False)
        test_notification.save()
        resp = self.client.delete(reverse("delete_notifications", kwargs={'pk': test_notification.id}))
        self.assertEqual(resp.status_code, 204)

    def test_update_flag_notification(self):
        test_notification = Notification.objects.create(user_id=self.user_id, title="title", text='text',
                                                        link="4",
                                                        is_read=False)
        test_notification.save()
        resp = self.client.put(reverse("update_notifications", kwargs={'pk': test_notification.id}),
                               data={'is_read': '1'},
                               content_type='application/json')
        self.assertEqual(resp.status_code, 200)

    def test_undead_notification(self):
        resp_before = self.client.get(reverse("unread_notifications", kwargs={'user_id': self.user_id}),
                                      **{"HTTP_AUTHORIZATION": f"Token {self.parent_token}"})
        unread_count_before = resp_before.data["unread_count"]
        print(f"unread notification before: {unread_count_before}")
        self.assertEqual(unread_count_before, 0)
        test_notification = Notification.objects.create(user_id=self.user_id, title="title", text='text',
                                                        link="4",
                                                        is_read=False)
        test_notification.save()
        resp_after = self.client.get(reverse("unread_notifications", kwargs={'user_id': self.user_id}),
                                     **{"HTTP_AUTHORIZATION": f"Token {self.parent_token}"})
        unread_count_after = resp_after.data["unread_count"]
        print(f"unread notification after: {unread_count_after}")
        self.assertEqual(unread_count_after, 1)
        self.assertEqual(resp_after.status_code, 200)

    def test_create_notification(self):
        resp = self.client.post(reverse("create_notifications"),
                                data=self.notification_data)
        self.assertEqual(resp.status_code, 201)
