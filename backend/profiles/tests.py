from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from jobs.models import Job
from profiles.badges import Badge, compute_badge
from profiles.models import ServiceProviderProfile
from ratings.models import Rating

User = get_user_model()
LOCMEM = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}


class ComputeBadgeTests(TestCase):
    def test_tiers(self):
        cases = [
            (None, 0, ''),
            (5.0, 0, ''),
            (3.9, 3, ''),             # below every average threshold
            (4.0, 1, Badge.RISING_TALENT),
            (4.9, 4, Badge.RISING_TALENT),   # great score, too few reviews for Top Rated
            (4.5, 5, Badge.TOP_RATED),
            (4.79, 40, Badge.TOP_RATED),     # many reviews, just under Plus
            (4.8, 15, Badge.TOP_RATED_PLUS),
            (4.4, 20, Badge.RISING_TALENT),
        ]
        for average, count, expected in cases:
            with self.subTest(average=average, count=count):
                self.assertEqual(compute_badge(average, count), expected)


@override_settings(CACHES=LOCMEM)
class BadgeLifecycleTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(email='c@example.com', password='x-pass-123', user_type='CLIENT')
        self.pro = User.objects.create_user(email='p@example.com', password='x-pass-123', user_type='PROVIDER')
        self.spp, _ = ServiceProviderProfile.objects.get_or_create(profile=self.pro.profile)

    def rate(self, score):
        job = Job.objects.create(client=self.client_user, title='Job', description='d', status='COMPLETED')
        return Rating.objects.create(
            job=job, rater=self.client_user, rated_user=self.pro,
            rating_type=Rating.RatingType.CLIENT_TO_PROVIDER, score=score,
        )

    def test_badge_follows_new_and_deleted_ratings(self):
        self.assertEqual(self.spp.badge, '')
        ratings = [self.rate(5) for _ in range(5)]
        self.spp.refresh_from_db()
        self.assertEqual((self.spp.badge, self.spp.rating_count), (Badge.TOP_RATED, 5))

        ratings[0].delete()
        self.spp.refresh_from_db()
        self.assertEqual((self.spp.badge, self.spp.rating_count), (Badge.RISING_TALENT, 4))

    def test_provider_to_client_ratings_do_not_count(self):
        job = Job.objects.create(client=self.client_user, title='Job', description='d', status='COMPLETED')
        Rating.objects.create(
            job=job, rater=self.pro, rated_user=self.client_user,
            rating_type=Rating.RatingType.PROVIDER_TO_CLIENT, score=5,
        )
        self.spp.refresh_from_db()
        self.assertEqual(self.spp.badge, '')

    def test_badge_is_in_public_provider_payloads(self):
        self.rate(5)
        api = APIClient()
        listing = api.get('/api/v1/profiles/providers/').data['results'][0]
        detail = api.get(f'/api/v1/profiles/providers/{self.pro.id}/').data
        self.assertEqual(listing['badge'], Badge.RISING_TALENT)
        self.assertEqual(detail['badge'], Badge.RISING_TALENT)
