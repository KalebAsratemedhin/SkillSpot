import uuid

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _
from cloudinary_storage.storage import RawMediaCloudinaryStorage

from jobs.models import Job

User = get_user_model()


def _attachment_storage():
    """Non-image chat files use Cloudinary raw storage."""
    return RawMediaCloudinaryStorage()


class Conversation(models.Model):
    """
    One conversation thread per pair of users (order-normalized participant1/participant2).
    Optional job is metadata only and must not create a separate room.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.SET_NULL,
        related_name='conversations',
        null=True,
        blank=True,
        help_text=_('Optional context only; rooms are per user pair, not per job')
    )
    participant1 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_as_participant1',
        help_text=_('First participant (lower UUID)')
    )
    participant2 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_as_participant2',
        help_text=_('Second participant (higher UUID)')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_message_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('Timestamp of the last message in this conversation')
    )
    # Denormalized — avoid COUNT(*) on every inbox list / badge read.
    participant1_unread = models.PositiveIntegerField(
        default=0,
        help_text=_('Unread messages for participant1'),
    )
    participant2_unread = models.PositiveIntegerField(
        default=0,
        help_text=_('Unread messages for participant2'),
    )
    last_message_preview = models.CharField(
        max_length=100,
        blank=True,
        default='',
        help_text=_('Truncated preview of the latest message'),
    )
    last_message_sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        help_text=_('Sender of the latest message'),
    )

    class Meta:
        ordering = ['-last_message_at', '-updated_at']
        indexes = [
            models.Index(fields=['participant1', '-last_message_at']),
            models.Index(fields=['participant2', '-last_message_at']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['participant1', 'participant2'],
                name='messaging_conversation_unique_pair',
            ),
        ]

    def __str__(self):
        job_info = f" - {self.job.title}" if self.job else ""
        return f"{self.participant1.email} & {self.participant2.email}{job_info}"

    def get_other_participant(self, user):
        """Get the other participant in the conversation"""
        if user == self.participant1:
            return self.participant2
        return self.participant1

    def unread_for(self, user):
        if user.id == self.participant1_id:
            return self.participant1_unread
        if user.id == self.participant2_id:
            return self.participant2_unread
        return 0

    def get_unread_count(self, user):
        """Backward-compatible alias — uses denormalized counters."""
        return self.unread_for(user)


class Message(models.Model):
    """
    Individual message within a conversation.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        help_text=_('The conversation this message belongs to')
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        help_text=_('User who sent the message')
    )
    content = models.TextField(
        help_text=_('Message content')
    )
    is_read = models.BooleanField(
        default=False,
        help_text=_('Whether the message has been read by the recipient')
    )
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('Timestamp when the message was read')
    )
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_("When the message reached the recipient's device (they were connected)")
    )
    reply_to = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies',
        help_text=_('Message this one replies to (same conversation)')
    )
    is_forwarded = models.BooleanField(
        default=False,
        help_text=_('Whether this message was forwarded from another chat')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender', '-created_at']),
            models.Index(fields=['conversation', 'is_read']),
        ]

    def __str__(self):
        return f"{self.sender.email}: {self.content[:50]}..."

    def mark_as_read(self):
        """Mark the message as read"""
        if not self.is_read:
            from django.utils import timezone
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])


class MessageAttachment(models.Model):
    """
    Optional file attachments for messages.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='attachments',
        help_text=_('The message this attachment belongs to')
    )
    file = models.FileField(
        upload_to='message_attachments/%Y/%m/%d/',
        storage=_attachment_storage,
        help_text=_('Uploaded file')
    )
    file_name = models.CharField(
        max_length=255,
        help_text=_('Original file name')
    )
    file_size = models.PositiveIntegerField(
        help_text=_('File size in bytes')
    )
    file_type = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('File MIME type')
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.message.id} - {self.file_name}"
