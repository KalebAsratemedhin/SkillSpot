from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def backfill_categories(apps, schema_editor):
    """Tag existing notifications so section dots work for history too."""
    Notification = apps.get_model('notifications', 'Notification')
    Notification.objects.filter(title='Payment received').update(category='PAYMENT')
    Notification.objects.filter(category='GENERAL', link__startswith='/contracts').update(category='CONTRACT')
    Notification.objects.filter(category='GENERAL', link__startswith='/jobs').update(category='JOB')
    Notification.objects.filter(category='GENERAL', title='New review').update(category='REVIEW')


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0002_rename_notificatio_recipie_created_idx_notificatio_recipie_a972ce_idx_and_more'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='notification',
            name='category',
            field=models.CharField(
                choices=[('GENERAL', 'General'), ('JOB', 'Job'), ('CONTRACT', 'Contract'), ('PAYMENT', 'Payment'), ('REVIEW', 'Review')],
                default='GENERAL',
                help_text="Area of the app this is about; drives the header section dots",
                max_length=16,
            ),
        ),
        migrations.AddIndex(
            model_name='notification',
            index=models.Index(fields=['recipient', 'category', 'read'], name='notif_recipient_cat_read_idx'),
        ),
        migrations.CreateModel(
            name='SectionSeen',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('section', models.CharField(choices=[('contracts', 'Contracts'), ('payments', 'Payments')], max_length=16)),
                ('seen_at', models.DateTimeField()),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sections_seen', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('user', 'section'), name='unique_section_seen_per_user')],
            },
        ),
        migrations.RunPython(backfill_categories, migrations.RunPython.noop),
    ]
