import sys
sys.path.insert(1, 'notification')
from django.test import TestCase

from api.models import Notification
# from users.models import BaseUser
from django.urls import reverse


class NotificationTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        print("setUpTestData: Run once to set up non-modified data for all class methods.")
        pass

    def setUp(self):
        self.notification_data = {'user_id': 4,
                                  'title': 'title',
                                  'text': 'text',
                                  'link': "https://",
                                  'is_read': False}
        self.user_id = '4'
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
                                                        link="https://",
                                                        is_read=False)
        test_notification.save()
        resp = self.client.put(reverse("update_notifications", kwargs={'pk': test_notification.id}),
                               data={'is_read': '1'},
                               content_type='application/json')
        self.assertEqual(resp.status_code, 200)

    def test_undead_notification(self):
        resp_before = self.client.get(reverse("unread_notifications", kwargs={'user_id': self.user_id}))
        unread_count_before = resp_before.data["unread_count"]
        print(f"unread notification before: {unread_count_before}")
        self.assertEqual(unread_count_before, 0)
        test_notification = Notification.objects.create(user_id=self.user_id, title="title", text='text',
                                                        link="https://",
                                                        is_read=False)
        test_notification.save()
        resp_after = self.client.get(reverse("unread_notifications", kwargs={'user_id': self.user_id}))
        unread_count_after = resp_after.data["unread_count"]
        print(f"unread notification before: {unread_count_after}")
        self.assertEqual(unread_count_after, 1)
        self.assertEqual(resp_after.status_code, 200)

    def test_create_notification(self):
        resp = self.client.post(reverse("create_notifications"),
                                data=self.notification_data)
        self.assertEqual(resp.status_code, 201)
