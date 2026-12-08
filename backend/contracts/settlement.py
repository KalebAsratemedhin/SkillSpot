"""
Closing rule: a contract can't be completed or ended while approved work is unpaid.

"Approved work" is:
  * a milestone marked COMPLETED (done, ready to pay) without a COMPLETED payment, or
  * a time entry the client APPROVED without a COMPLETED payment.

Work that was never approved (pending/in-progress milestones, hours awaiting
approval) does not block closing.
"""
from decimal import Decimal

from django.db.models import Q
from rest_framework.exceptions import ValidationError


def outstanding(contract):
    """Approved-but-unpaid work on a contract, with the amount it comes to."""
    from payments.models import Payment
    from .models import ContractMilestone, TimeEntry

    paid = Payment.PaymentStatus.COMPLETED
    in_flight = (Payment.PaymentStatus.PENDING, Payment.PaymentStatus.PROCESSING)

    milestones = list(
        contract.milestones.filter(status=ContractMilestone.MilestoneStatus.COMPLETED)
        .exclude(payments__status=paid)
        .distinct()
    )
    entries = list(
        contract.time_entries.filter(status=TimeEntry.TimeEntryStatus.APPROVED)
        .exclude(payments__status=paid)
        .distinct()
    )
    amount = sum((m.amount or Decimal('0') for m in milestones), Decimal('0'))
    amount += sum((e.amount or Decimal('0') for e in entries), Decimal('0'))
    processing = Payment.objects.filter(contract=contract, status__in=in_flight).filter(
        Q(milestone__in=milestones) | Q(time_entry__in=entries)
    ).exists()
    hours = sum((e.hours for e in entries), Decimal('0'))

    return {
        'amount': amount.quantize(Decimal('0.01')),
        'milestones': [{'id': str(m.id), 'title': m.title, 'amount': str(m.amount)} for m in milestones],
        'time_entries': len(entries),
        'hours': hours,
        'processing': processing,
    }


def serialize(owed):
    """JSON-safe copy for API payloads."""
    return {**owed, 'amount': str(owed['amount']), 'hours': str(owed['hours'])}


def describe(owed):
    parts = []
    if owed['milestones']:
        n = len(owed['milestones'])
        parts.append(f"{n} approved milestone{'s' if n != 1 else ''}")
    if owed['time_entries']:
        hours = owed['hours'].normalize()
        parts.append(f"{hours:f} approved hour{'' if hours == 1 else 's'}")
    what = ' and '.join(parts)
    if owed['processing']:
        return f'A payment for {what} is still processing. You can close the contract once it clears.'
    return f'Pay for {what} (${owed["amount"]:.2f}) before closing this contract.'


def assert_settled(contract):
    """Raise a 400 explaining what is owed if approved work is unpaid."""
    owed = outstanding(contract)
    if owed['milestones'] or owed['time_entries']:
        raise ValidationError({
            'status': [describe(owed)],
            'outstanding': serialize(owed),
        })
