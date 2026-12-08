"""
Server-side response caching for read-heavy public endpoints.

Design
------
* **Namespaced lists.** List responses (job browse, provider directory, tags) live
  under a namespace whose version number is part of every key. Invalidating a
  namespace is a single INCR: old keys stop being read and expire on their own.
  Versions start from a millisecond timestamp, so if Redis evicts a version key
  it never comes back as a number that old entries were written under.
* **Keyed details.** Detail responses (one job, one provider) use plain keys and
  are deleted directly when something they depend on changes.
* **Shared, not per-user.** Responses are cached per *audience* ("anon" or "auth"),
  never per user. Per-user fields are stripped before caching and overlaid per
  request (see jobs.views), so one cached page serves every signed-in user.
* **Invalidate after commit.** Signal handlers defer invalidation with
  transaction.on_commit, so a concurrent read cannot re-cache pre-commit data.
* **Fail open.** Any cache backend error is logged and treated as a miss; a Redis
  outage slows requests down but never breaks them.
* TTLs are a backstop only (writes invalidate explicitly) and carry a little
  jitter so entries written together do not all expire together.
"""
import hashlib
import logging
import random
import time
from urllib.parse import urlencode

from django.core.cache import cache
from django.db import transaction

logger = logging.getLogger(__name__)

# Namespaces (list caches)
JOBS = 'jobs'
PROVIDERS = 'providers'
TAGS = 'tags'

# Backstop TTLs in seconds
TTL = {
    JOBS: 5 * 60,
    PROVIDERS: 10 * 60,
    TAGS: 60 * 60,
    'job_detail': 5 * 60,
    'provider_detail': 10 * 60,
}

AUDIENCES = ('anon', 'auth')
CACHE_HEADER = 'X-Cache'


# --------------------------------------------------------------------------- #
# Fail-open primitives
# --------------------------------------------------------------------------- #

def _safe(op, *args, default=None, **kwargs):
    try:
        return op(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - any backend failure must degrade to a miss
        # One line, no traceback: during an outage this fires on every request.
        logger.warning('cache %s failed: %r', getattr(op, '__name__', 'op'), exc)
        return default


def get(key):
    return _safe(cache.get, key)


def store(key, value, ttl):
    jittered = int(ttl * random.uniform(0.9, 1.1))
    _safe(cache.set, key, value, jittered)


def delete_many(keys):
    keys = list(keys)
    if keys:
        _safe(cache.delete_many, keys)


# --------------------------------------------------------------------------- #
# Keys
# --------------------------------------------------------------------------- #

def audience(request):
    user = getattr(request, 'user', None)
    return 'auth' if getattr(user, 'is_authenticated', False) else 'anon'


def query_fingerprint(request):
    """Stable hash of the query string; keeps repeated params (skills=a&skills=b)."""
    items = sorted(
        (k, v) for k, values in request.query_params.lists() for v in values
    )
    if not items:
        return 'default'
    return hashlib.md5(urlencode(items).encode(), usedforsecurity=False).hexdigest()


def _version_key(ns):
    return f'ns:{ns}'


def version(ns):
    key = _version_key(ns)
    v = _safe(cache.get, key)
    if v is None:
        seed = int(time.time() * 1000)
        _safe(cache.add, key, seed, None)
        v = _safe(cache.get, key) or seed
    return int(v)


def list_key(ns, request, *, shared=False):
    """shared=True: the payload is identical for every viewer, so skip the audience split."""
    who = 'all' if shared else audience(request)
    return f'{ns}:v{version(ns)}:{who}:{query_fingerprint(request)}'


def job_detail_keys(job_id):
    return [f'job:{job_id}:{a}' for a in AUDIENCES]


def job_detail_key(job_id, request):
    return f'job:{job_id}:{audience(request)}'


def provider_detail_key(user_id):
    return f'provider:{user_id}'


# --------------------------------------------------------------------------- #
# Invalidation (deferred to commit)
# --------------------------------------------------------------------------- #

def _bump_now(ns):
    key = _version_key(ns)
    try:
        cache.incr(key)
    except ValueError:  # missing: start a fresh, never-before-used version
        _safe(cache.set, key, int(time.time() * 1000), None)
    except Exception as exc:  # noqa: BLE001
        logger.warning('cache bump %s failed: %r', ns, exc)


def bump(*namespaces):
    for ns in namespaces:
        transaction.on_commit(lambda ns=ns: _bump_now(ns))


def invalidate_jobs(*job_ids):
    keys = [k for jid in job_ids if jid for k in job_detail_keys(jid)]
    if keys:
        transaction.on_commit(lambda: delete_many(keys))


def invalidate_providers(*user_ids):
    keys = [provider_detail_key(uid) for uid in user_ids if uid]
    if keys:
        transaction.on_commit(lambda: delete_many(keys))
