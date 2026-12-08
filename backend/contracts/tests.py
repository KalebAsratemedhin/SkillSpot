"""Closing rule: approved milestones / approved hours must be paid before a contract closes."""
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from contracts.models import Contract, ContractMilestone, TimeEntry
from payments.models import Payment

User = get_user_model()
LOCMEM = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}


@override_settings(CACHES=LOCMEM)
class CloseRequiresSettlementTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(email='c@example.com', password='x-pass-123', user_type='CLIENT')
        self.pro = User.objects.create_user(email='p@example.com', password='x-pass-123', user_type='PROVIDER')
        self.api = APIClient()
        self.api.force_authenticate(self.client_user)

    def contract(self, schedule='FIXED', **kw):
        return Contract.objects.create(
            client=self.client_user, provider=self.pro, title='Work', description='d', terms='t',
            total_amount=Decimal('300'), payment_schedule=schedule,
            hourly_rate=Decimal('40') if schedule == 'HOURLY' else None,
            start_date=date.today(), status=Contract.ContractStatus.ACTIVE, **kw,
        )

    def close(self, contract, status='COMPLETED', user=None):
        if user:
            self.api.force_authenticate(user)
        return self.api.patch(f'/api/v1/contracts/{contract.id}/', {'status': status}, format='json')

    def pay(self, contract, amount, status='COMPLETED', **link):
        return Payment.objects.create(
            contract=contract, payer=self.client_user, recipient=self.pro,
            amount=amount, status=status, **link,
        )

    # --- milestones ------------------------------------------------------- #
    def test_approved_unpaid_milestone_blocks_complete_and_terminate(self):
        c = self.contract()
        ContractMilestone.objects.create(contract=c, title='Phase 1', amount=Decimal('100'), status='COMPLETED')
        for status in ('COMPLETED', 'TERMINATED'):
            res = self.close(c, status)
            self.assertEqual(res.status_code, 400, status)
            self.assertIn('Pay for 1 approved milestone', res.data['error'])
        c.refresh_from_db()
        self.assertEqual(c.status, 'ACTIVE')

    def test_paid_milestone_allows_close(self):
        c = self.contract()
        m = ContractMilestone.objects.create(contract=c, title='Phase 1', amount=Decimal('100'), status='COMPLETED')
        self.pay(c, Decimal('100'), milestone=m)
        self.assertEqual(self.close(c).status_code, 200)

    def test_unapproved_milestones_do_not_block(self):
        c = self.contract()
        ContractMilestone.objects.create(contract=c, title='Later', amount=Decimal('100'), status='PENDING')
        ContractMilestone.objects.create(contract=c, title='Doing', amount=Decimal('100'), status='IN_PROGRESS')
        self.assertEqual(self.close(c).status_code, 200)

    def test_processing_payment_still_blocks_with_its_own_message(self):
        c = self.contract()
        m = ContractMilestone.objects.create(contract=c, title='Phase 1', amount=Decimal('100'), status='COMPLETED')
        self.pay(c, Decimal('100'), status='PROCESSING', milestone=m)
        res = self.close(c)
        self.assertEqual(res.status_code, 400)
        self.assertIn('still processing', res.data['error'])

    # --- hours ------------------------------------------------------------ #
    def test_approved_unpaid_hours_block_and_pending_hours_do_not(self):
        c = self.contract('HOURLY')
        TimeEntry.objects.create(contract=c, provider=self.pro, date=date.today(), hours=Decimal('2'), status='PENDING_APPROVAL')
        approved = TimeEntry.objects.create(contract=c, provider=self.pro, date=date.today(), hours=Decimal('3'), status='APPROVED')
        res = self.close(c, user=self.pro)  # either party is blocked
        self.assertEqual(res.status_code, 400)
        self.assertIn('3 approved hours ($120.00)', res.data['error'])

        self.pay(c, Decimal('120'), time_entry=approved)
        self.api.force_authenticate(self.client_user)
        self.assertEqual(self.close(c).status_code, 200)

    def test_detail_reports_outstanding_while_active(self):
        c = self.contract('HOURLY')
        TimeEntry.objects.create(contract=c, provider=self.pro, date=date.today(), hours=Decimal('1'), status='APPROVED')
        data = self.api.get(f'/api/v1/contracts/{c.id}/').data['outstanding']
        self.assertEqual((data['time_entries'], data['amount']), (1, '40.00'))
