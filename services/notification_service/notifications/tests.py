import json

from django.test import TestCase
from django.urls import reverse

from notifications.domain.observers import AppointmentNotificationEvent, EmailObserver, LogObserver, Subject
from notifications.models import NotificationLog


class ObserverTests(TestCase):
    def test_subject_notifies_multiple_observers(self):
        subject = Subject()
        subject.attach(EmailObserver())
        subject.attach(LogObserver())

        messages = subject.notify(AppointmentNotificationEvent(appointment_id=10))

        self.assertEqual(len(messages), 2)
        self.assertIn("E-mail", messages[0])
        self.assertIn("Log", messages[1])


class NotificationViewTests(TestCase):
    def test_send_notification_endpoint_creates_logs(self):
        response = self.client.post(
            reverse("send_notification"),
            data=json.dumps({"appointment_id": 10}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(NotificationLog.objects.count(), 3)
