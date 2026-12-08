from django.db import migrations, models
from django.db.models import Avg, Count

# Frozen copy of profiles.badges at the time of this migration.
TIERS = (
    ('TOP_RATED_PLUS', 15, 4.8),
    ('TOP_RATED', 5, 4.5),
    ('RISING_TALENT', 1, 4.0),
)


def _badge(average, count):
    if not count or average is None:
        return ''
    for badge, min_count, min_average in TIERS:
        if count >= min_count and float(average) >= min_average:
            return badge
    return ''


def backfill(apps, schema_editor):
    ServiceProviderProfile = apps.get_model('profiles', 'ServiceProviderProfile')
    Rating = apps.get_model('ratings', 'Rating')
    stats = {
        row['rated_user_id']: row
        for row in Rating.objects.filter(rating_type='CLIENT_TO_PROVIDER')
        .values('rated_user_id')
        .annotate(average=Avg('score'), count=Count('id'))
    }
    for spp in ServiceProviderProfile.objects.select_related('profile'):
        row = stats.get(spp.profile.user_id)
        count = row['count'] if row else 0
        average = round(row['average'], 2) if row else 0
        spp.rating_count = count
        spp.average_rating = average
        spp.badge = _badge(average, count)
        spp.save(update_fields=['rating_count', 'average_rating', 'badge'])


class Migration(migrations.Migration):

    dependencies = [
        ('profiles', '0004_profile_last_seen_at'),
        ('ratings', '__first__'),
    ]

    operations = [
        migrations.AddField(
            model_name='serviceproviderprofile',
            name='rating_count',
            field=models.PositiveIntegerField(default=0, help_text='Number of client reviews (CLIENT_TO_PROVIDER ratings)'),
        ),
        migrations.AddField(
            model_name='serviceproviderprofile',
            name='badge',
            field=models.CharField(
                blank=True,
                choices=[('TOP_RATED_PLUS', 'Top Rated Plus'), ('TOP_RATED', 'Top Rated'), ('RISING_TALENT', 'Rising Talent')],
                default='',
                help_text='Earned from client reviews; see profiles.badges',
                max_length=20,
            ),
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
