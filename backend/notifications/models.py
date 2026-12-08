import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Notification(models.Model):
    """In-app notification for a user. Created synchronously or via Celery."""

    class Category(models.TextChoices):
        GENERAL = 'GENERAL', _('General')
        JOB = 'JOB', _('Job')
        CONTRACT = 'CONTRACT', _('Contract')
        PAYMENT = 'PAYMENT', _('Payment')
        REVIEW = 'REVIEW', _('Review')

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text=_('User who receives this notification'),
    )
    title = models.CharField(
        max_length=255,
        help_text=_('Short title'),
    )
    message = models.TextField(
        blank=True,
        help_text=_('Optional longer message'),
    )
    link = models.CharField(
        max_length=500,
        blank=True,
        help_text=_('Optional URL or path to open when clicked'),
    )
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications_triggered',
        help_text=_('User who triggered this notification (e.g. applicant, client)'),
    )
    category = models.CharField(
        max_length=16,
        choices=Category.choices,
        default=Category.GENERAL,
        help_text=_('Area of the app this is about; drives the header section dots'),
    )
    read = models.BooleanField(
        default=False,
        help_text=_('Whether the recipient has read it'),
    )
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the notification was read'),
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', '-created_at']),
            models.Index(fields=['recipient', 'read']),
            models.Index(fields=['recipient', 'category', 'read'], name='notif_recipient_cat_read_idx'),
        ]

    def __str__(self):
        return f"{self.title} -> {self.recipient_id}"


class SectionSeen(models.Model):
    """When a user last looked at a section (Contracts, Payments). Newer unread
    notifications in that section's category light up its header dot."""

    class Section(models.TextChoices):
        CONTRACTS = 'contracts', _('Contracts')
        PAYMENTS = 'payments', _('Payments')

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sections_seen')
    section = models.CharField(max_length=16, choices=Section.choices)
    seen_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'section'], name='unique_section_seen_per_user'),
        ]

    def __str__(self):
        return f'{self.user_id} saw {self.section} at {self.seen_at}'







