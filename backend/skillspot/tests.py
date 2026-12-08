"""Tests for response caching (skillspot.cache) and its signal-driven invalidation."""
import os
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from jobs.models import Job, JobApplication
from profiles.models import ServiceProviderProfile, Tag
from ratings.models import Rating

User = get_user_model()

# Set TEST_REDIS_URL (e.g. redis://localhost:6379/15, a spare DB: it is flushed) to run against Redis.
_TEST_REDIS_URL = os.environ.get('TEST_REDIS_URL')
TEST_CACHES = {'default': (
    {'BACKEND': 'django.core.cache.backends.redis.RedisCache', 'LOCATION': _TEST_REDIS_URL, 'KEY_PREFIX': 'test'}
    if _TEST_REDIS_URL else
    {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache', 'KEY_PREFIX': 'test'}
)}
JOBS_URL = '/api/v1/jobs/'
PROVIDERS_URL = '/api/v1/profiles/providers/'
TAGS_URL = '/api/v1/profiles/tags/'


@override_settings(CACHES=TEST_CACHES)
class CacheTestBase(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(email='client@example.com', password='x-pass-123', user_type='CLIENT')
        self.pro_a = User.objects.create_user(email='a@example.com', password='x-pass-123', user_type='PROVIDER')
        self.pro_b = User.objects.create_user(email='b@example.com', password='x-pass-123', user_type='PROVIDER')
        for pro, name in ((self.pro_a, 'Alem'), (self.pro_b, 'Bethel')):
            pro.first_name = name
            pro.save()  # profiles.signals syncs the name onto the profile
            ServiceProviderProfile.objects.get_or_create(profile=pro.profile)
        self.job = Job.objects.create(client=self.client_user, title='Fix sink', description='Leaky')
        cache.clear()

    def write(self, fn, *args, **kwargs):
        """Run a write and the on-commit invalidations it schedules (TestCase never commits)."""
        with self.captureOnCommitCallbacks(execute=True):
            return fn(*args, **kwargs)

    def get(self, url, user=None):
        client = APIClient()
        if user is not None:
            client.force_authenticate(user)
        return client.get(url)


class JobListCacheTests(CacheTestBase):
    def test_second_request_is_a_hit_and_touches_no_database(self):
        self.assertEqual(self.get(JOBS_URL)['X-Cache'], 'MISS')
        with self.assertNumQueries(0):
            res = self.get(JOBS_URL)
        self.assertEqual(res['X-Cache'], 'HIT')
        self.assertEqual(res.data['count'], 1)

    def test_new_job_shows_up_immediately(self):
        self.get(JOBS_URL)
        self.write(Job.objects.create, client=self.client_user, title='Paint fence', description='White')
        res = self.get(JOBS_URL)
        self.assertEqual(res['X-Cache'], 'MISS')
        self.assertEqual(res.data['count'], 2)

    def test_signed_in_users_share_one_entry_but_see_their_own_application(self):
        self.write(JobApplication.objects.create, job=self.job, provider=self.pro_a, cover_letter='Me!')
        first = self.get(JOBS_URL, self.pro_b)
        self.assertEqual(first['X-Cache'], 'MISS')
        self.assertIsNone(first.data['results'][0]['my_application'])

        second = self.get(JOBS_URL, self.pro_a)
        self.assertEqual(second['X-Cache'], 'HIT')
        self.assertEqual(second.data['results'][0]['my_application']['cover_letter'], 'Me!')
        self.assertEqual(second.data['results'][0]['applications_count'], 1)

    def test_applying_refreshes_application_count(self):
        self.assertEqual(self.get(JOBS_URL).data['results'][0]['applications_count'], 0)
        self.write(JobApplication.objects.create, job=self.job, provider=self.pro_a)
        self.assertEqual(self.get(JOBS_URL).data['results'][0]['applications_count'], 1)

    def test_guests_do_not_get_signed_in_payload(self):
        self.get(JOBS_URL, self.pro_a)
        res = self.get(JOBS_URL)
        self.assertEqual(res['X-Cache'], 'MISS')
        self.assertIsNone(res.data['results'][0]['client_email'])

    def test_repeated_query_params_are_distinct_keys(self):
        s1 = Tag.objects.create(name='000 test plumbing', category='SKILL')
        s2 = Tag.objects.create(name='000 test painting', category='SKILL')
        self.write(self.job.required_skills.add, s1)
        one = self.get(f'{JOBS_URL}?skills={s1.id}')
        both = self.get(f'{JOBS_URL}?skills={s1.id}&skills={s2.id}')
        self.assertEqual(both['X-Cache'], 'MISS')
        self.assertEqual(one.data['count'], 1)

    def test_personal_filters_bypass_the_cache(self):
        res = self.get(f'{JOBS_URL}?exclude_applied=true', self.pro_a)
        self.assertNotIn('X-Cache', res)

    def test_cache_outage_degrades_to_uncached(self):
        with mock.patch.object(cache, 'get', side_effect=ConnectionError('down')), \
                mock.patch.object(cache, 'set', side_effect=ConnectionError('down')):
            res = self.get(JOBS_URL)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['count'], 1)


class JobDetailCacheTests(CacheTestBase):
    def url(self, job=None):
        return f'{JOBS_URL}{(job or self.job).id}/'

    def test_hit_then_invalidated_by_edit(self):
        self.get(self.url())
        self.assertEqual(self.get(self.url())['X-Cache'], 'HIT')
        self.job.title = 'Fix kitchen sink'
        self.write(self.job.save)
        res = self.get(self.url())
        self.assertEqual(res['X-Cache'], 'MISS')
        self.assertEqual(res.data['title'], 'Fix kitchen sink')

    def test_drafts_are_never_cached_or_leaked(self):
        draft = Job.objects.create(client=self.client_user, title='Secret', description='x', status='DRAFT')
        self.assertEqual(self.get(self.url(draft), self.client_user).status_code, 200)
        self.assertEqual(self.get(self.url(draft), self.pro_a).status_code, 404)
        self.assertEqual(self.get(self.url(draft)).status_code, 404)


class ProviderCacheTests(CacheTestBase):
    def detail_url(self, user):
        return f'{PROVIDERS_URL}{user.id}/'

    def test_list_is_shared_and_refreshes_on_profile_change(self):
        self.get(PROVIDERS_URL)
        self.assertEqual(self.get(PROVIDERS_URL, self.pro_a)['X-Cache'], 'HIT')
        self.pro_a.first_name = 'Abel'
        self.write(self.pro_a.save)
        names = [p['full_name'] for p in self.get(PROVIDERS_URL).data['results']]
        self.assertIn('Abel', names)

    def test_detail_refreshes_when_rated(self):
        self.job.status = Job.JobStatus.COMPLETED
        self.write(self.job.save)
        self.get(self.detail_url(self.pro_a))
        self.assertEqual(self.get(self.detail_url(self.pro_a))['X-Cache'], 'HIT')
        self.write(
            Rating.objects.create,
            job=self.job, rater=self.client_user, rated_user=self.pro_a,
            rating_type=Rating.RatingType.CLIENT_TO_PROVIDER, score=5,
        )
        res = self.get(self.detail_url(self.pro_a))
        self.assertEqual(res['X-Cache'], 'MISS')
        self.assertEqual(res.data['rating']['count'], 1)

    def test_detail_refreshes_when_skills_change(self):
        self.get(self.detail_url(self.pro_a))
        tag = Tag.objects.create(name='000 test tiling', category='SKILL')
        self.write(self.pro_a.profile.provider_profile.skills.add, tag)
        res = self.get(self.detail_url(self.pro_a))
        self.assertEqual([s['name'] for s in res.data['skills']], ['000 test tiling'])

    def test_other_providers_detail_stays_cached(self):
        self.get(self.detail_url(self.pro_b))
        profile = self.pro_a.profile
        profile.bio = 'New bio'
        self.write(profile.save)
        self.assertEqual(self.get(self.detail_url(self.pro_b))['X-Cache'], 'HIT')


class TagCacheTests(CacheTestBase):
    def test_new_tag_invalidates_list(self):
        self.get(TAGS_URL)
        self.assertEqual(self.get(TAGS_URL)['X-Cache'], 'HIT')
        self.write(Tag.objects.create, name='000 test roofing', category='SKILL')
        res = self.get(TAGS_URL)
        self.assertEqual(res['X-Cache'], 'MISS')
        self.assertIn('000 test roofing', [t['name'] for t in res.data['results']])

    def test_last_login_updates_do_not_flush_caches(self):
        self.get(JOBS_URL)
        self.write(self.pro_a.save, update_fields=['last_login'])
        self.assertEqual(self.get(JOBS_URL)['X-Cache'], 'HIT')
