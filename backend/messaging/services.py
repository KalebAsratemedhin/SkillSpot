"""
Message write path: persist, update denormalized counters/previews, fan out.
"""
from django.db import IntegrityError
from django.db.models import F
from django.utils import timezone

from .models import Conversation, Message
from .realtime import (
    broadcast_chat_message,
    broadcast_inbox_to_participants,
    broadcast_receipt,
    serialize_message_for_ws,
)


MAX_MESSAGE_LENGTH = 5000


def ensure_conversation_between(user_a, user_b, job=None) -> Conversation:
    """
    Return the unique pair conversation for two users; create if missing.
    participant1/participant2 are ordered by user UUID (same as ConversationCreateSerializer).
    Existing chats are left unchanged (job is only set on create).
    """
    if user_a is None or user_b is None:
        raise ValueError('Both users are required.')
    if user_a.id == user_b.id:
        raise ValueError('Cannot create a conversation with one user.')

    if user_a.id > user_b.id:
        participant1, participant2 = user_b, user_a
    else:
        participant1, participant2 = user_a, user_b

    existing = Conversation.objects.filter(
        participant1=participant1,
        participant2=participant2,
    ).first()
    if existing is not None:
        return existing

    try:
        return Conversation.objects.create(
            participant1=participant1,
            participant2=participant2,
            job=job,
        )
    except IntegrityError:
        # Concurrent create for the same pair.
        return Conversation.objects.get(
            participant1=participant1,
            participant2=participant2,
        )


def create_and_broadcast_message(
    *,
    conversation: Conversation,
    sender,
    content: str,
    allow_empty: bool = False,
    reply_to: Message | None = None,
    is_forwarded: bool = False,
    broadcast: bool = True,
) -> Message:
    """
    Create a message, bump the recipient's unread counter, update preview,
    broadcast to the open chat room and both users' inbox sockets.
    """
    text = (content or '').strip()
    if not text:
        if not allow_empty:
            raise ValueError('Message content is empty.')
        text = ''
    if len(text) > MAX_MESSAGE_LENGTH:
        raise ValueError(f'Message exceeds {MAX_MESSAGE_LENGTH} characters.')

    if sender.id not in (conversation.participant1_id, conversation.participant2_id):
        raise PermissionError('Sender is not a participant.')

    if reply_to is not None and reply_to.conversation_id != conversation.id:
        reply_to = None

    recipient_id = (
        conversation.participant1_id
        if sender.id == conversation.participant2_id
        else conversation.participant2_id
    )
    from .presence import is_online

    msg = Message.objects.create(
        conversation=conversation,
        sender=sender,
        content=text,
        reply_to=reply_to,
        is_forwarded=is_forwarded,
        # Recipient has an open socket → it reaches their device right away.
        delivered_at=timezone.now() if is_online(recipient_id) else None,
    )

    now = timezone.now()
    preview = text[:100] if text else 'Shared a file'
    recipient_is_p1 = sender.id == conversation.participant2_id

    updates = {
        'last_message_at': now,
        'last_message_preview': preview,
        'last_message_sender_id': sender.id,
        'updated_at': now,
    }
    if recipient_is_p1:
        updates['participant1_unread'] = F('participant1_unread') + 1
    else:
        updates['participant2_unread'] = F('participant2_unread') + 1

    Conversation.objects.filter(pk=conversation.pk).update(**updates)
    conversation.refresh_from_db()

    if broadcast:
        payload = serialize_message_for_ws(msg)
        broadcast_chat_message(conversation.id, payload)
    broadcast_inbox_to_participants(conversation, event='conversation_updated')
    return msg


def mark_delivered_for_user(user) -> int:
    """
    The user just connected: everything sent to them so far has now reached
    their device. Stamp delivered_at and tell the senders' open chats.
    """
    from django.db.models import Q

    now = timezone.now()
    pending = (
        Message.objects.filter(delivered_at__isnull=True)
        .exclude(sender=user)
        .filter(Q(conversation__participant1=user) | Q(conversation__participant2=user))
    )
    conversation_ids = list(pending.values_list('conversation_id', flat=True).distinct())
    if not conversation_ids:
        return 0
    updated = Message.objects.filter(
        pk__in=list(pending.values_list('pk', flat=True))
    ).update(delivered_at=now)
    for conversation_id in conversation_ids:
        broadcast_receipt(conversation_id, user_id=user.id, status='delivered', at=now)
    return updated


def mark_conversation_read(*, conversation: Conversation, user) -> int:
    """
    Mark the other party's messages as read, zero this user's unread counter,
    notify their inbox socket.
    """
    if user.id not in (conversation.participant1_id, conversation.participant2_id):
        raise PermissionError('User is not a participant.')

    now = timezone.now()
    incoming = Message.objects.filter(conversation=conversation).exclude(sender=user)
    incoming.filter(delivered_at__isnull=True).update(delivered_at=now)
    updated = incoming.filter(is_read=False).update(is_read=True, read_at=now)
    if updated:
        broadcast_receipt(conversation.id, user_id=user.id, status='read', at=now)

    if user.id == conversation.participant1_id:
        Conversation.objects.filter(pk=conversation.pk).update(participant1_unread=0)
    else:
        Conversation.objects.filter(pk=conversation.pk).update(participant2_unread=0)

    conversation.refresh_from_db()
    from .realtime import broadcast_inbox_update
    broadcast_inbox_update(user.id, conversation, event='conversation_read')
    return updated
