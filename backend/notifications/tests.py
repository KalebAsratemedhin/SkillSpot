"""Header section dots: per-category notifications vs. when the user last opened the section."""
from datetime import date
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from contracts.models import Contract, ContractMilestone, TimeEntry
from notifications.models import Notification
from notifications.tasks import send_in_app_notification

User = get_user_model()
TEST_SETTINGS = dict(
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
    CHANNEL_LAYERS={'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}},
)


def run_now(**kwargs):
    """Stand-in for .delay(): create the notification inline."""
    return send_in_app_notification.apply(kwargs=kwargs)


@override_settings(**TEST_SETTINGS)
@mock.patch('notifications.tasks.send_in_app_notification.delay', side_effect=run_now)
class SectionDotTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(email='c@example.com', password='x-pass-123', user_type='CLIENT')
        self.pro = User.objects.create_user(email='p@example.com', password='x-pass-123', user_type='PROVIDER')
        self.contract = Contract.objects.create(
            client=self.client_user, provider=self.pro, title='Site build', description='d', terms='t',
            total_amount=Decimal('300'), payment_schedule='FIXED', start_date=date.today(),
            status=Contract.ContractStatus.ACTIVE,
        )

    def api(self, user):
        c = APIClient()
        c.force_authenticate(user)
        return c

    def sections(self, user):
        return self.api(user).get('/api/v1/notifications/sections/').data

    def test_milestone_completed_by_provider_lights_clients_contracts_dot(self, _):
        m = ContractMilestone.objects.create(contract=self.contract, title='Design', amount=Decimal('100'))
        res = self.api(self.pro).patch(f'/api/v1/contracts/milestones/{m.id}/', {'status': 'COMPLETED'}, format='json')
        self.assertEqual(res.status_code, 200)
        n = Notification.objects.get(recipient=self.client_user)
        self.assertEqual((n.title, n.category), ('Milestone ready for payment', 'CONTRACT'))
        self.assertEqual(self.sections(self.client_user), {'contracts': 1, 'payments': 0})
        self.assertEqual(self.sections(self.pro), {'contracts': 0, 'payments': 0})  # actor isn't notified

    def test_opening_section_clears_dot_without_marking_read(self, _):
        run_now(recipient_id=str(self.pro.id), title='Payment received', category='PAYMENT')
        self.assertEqual(self.sections(self.pro)['payments'], 1)

        res = self.api(self.pro).post('/api/v1/notifications/sections/payments/seen/')
        self.assertEqual(res.data, {'contracts': 0, 'payments': 0})
        self.assertFalse(Notification.objects.get(recipient=self.pro).read)  # bell still shows it

        # Something newer lights it again.
        run_now(recipient_id=str(self.pro.id), title='Payment received', category='PAYMENT')
        self.assertEqual(self.sections(self.pro)['payments'], 1)

    def test_reading_the_notification_also_clears_dot(self, _):
        run_now(recipient_id=str(self.pro.id), title='New contract', category='CONTRACT')
        n = Notification.objects.get(recipient=self.pro)
        self.api(self.pro).patch(f'/api/v1/notifications/{n.id}/', {'read': True}, format='json')
        self.assertEqual(self.sections(self.pro)['contracts'], 0)

    def test_hours_logged_and_approved_notify_the_other_party(self, _):
        self.contract.payment_schedule = 'HOURLY'
        self.contract.hourly_rate = Decimal('40')
        self.contract.save()
        res = self.api(self.pro).post(
            f'/api/v1/contracts/{self.contract.id}/time-entries/',
            {'date': str(date.today()), 'hours': '2.5', 'description': 'work'}, format='json',
        )
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(Notification.objects.get(recipient=self.client_user).title, 'Hours logged')

        entry = TimeEntry.objects.get()
        self.api(self.client_user).patch(f'/api/v1/contracts/time-entries/{entry.id}/', {'status': 'APPROVED'}, format='json')
        self.assertEqual(Notification.objects.get(recipient=self.pro).title, 'Hours approved')
        self.assertEqual(self.sections(self.pro)['contracts'], 1)

    def test_unknown_section_is_404(self, _):
        self.assertEqual(self.api(self.pro).post('/api/v1/notifications/sections/jobs/seen/').status_code, 404)
