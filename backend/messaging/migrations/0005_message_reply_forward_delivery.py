# Replies, forwards and delivery receipts on messages.

import django.db.models.deletion
from django.db import migrations, models


def backfill_delivered(apps, schema_editor):
    """Messages already read were obviously delivered."""
    Message = apps.get_model('messaging', 'Message')
    Message.objects.filter(is_read=True, delivered_at__isnull=True).update(
        delivered_at=models.F('read_at')
    )


class Migration(migrations.Migration):

    dependencies = [
        ('messaging', '0004_conversation_unread_and_preview'),
    ]

    operations = [
        migrations.AddField(
            model_name='message',
            name='delivered_at',
            field=models.DateTimeField(
                blank=True,
                help_text="When the message reached the recipient's device (they were connected)",
                null=True,
            ),
        ),
        migrations.AddField(
            model_name='message',
            name='reply_to',
            field=models.ForeignKey(
                blank=True,
                help_text='Message this one replies to (same conversation)',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='replies',
                to='messaging.message',
            ),
        ),
        migrations.AddField(
            model_name='message',
            name='is_forwarded',
            field=models.BooleanField(
                default=False,
                help_text='Whether this message was forwarded from another chat',
            ),
        ),
        migrations.RunPython(backfill_delivered, migrations.RunPython.noop),
    ]
