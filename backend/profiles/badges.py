"""
Provider badges, earned from client feedback (CLIENT_TO_PROVIDER ratings).

The badge is stored on ServiceProviderProfile (badge, rating_count) and refreshed
whenever one of the provider's ratings is saved or deleted, so every API payload
can show it without extra queries. Tiers are checked best-first; the first one a
provider qualifies for wins.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class Badge(models.TextChoices):
    TOP_RATED_PLUS = 'TOP_RATED_PLUS', _('Top Rated Plus')
    TOP_RATED = 'TOP_RATED', _('Top Rated')
    RISING_TALENT = 'RISING_TALENT', _('Rising Talent')


# (badge, minimum number of client reviews, minimum average score out of 5)
TIERS = (
    (Badge.TOP_RATED_PLUS, 15, 4.8),
    (Badge.TOP_RATED, 5, 4.5),
    (Badge.RISING_TALENT, 1, 4.0),
)


def compute_badge(average, count):
    """Badge code for a provider's review stats, or '' when none is earned."""
    if not count or average is None:
        return ''
    average = float(average)
    for badge, min_count, min_average in TIERS:
        if count >= min_count and average >= min_average:
            return badge.value
    return ''


def badge_of(user):
    """A user's provider badge code, or None (clients, providers without one)."""
    profile = getattr(user, 'profile', None)
    provider_profile = getattr(profile, 'provider_profile', None) if profile else None
    return (provider_profile.badge or None) if provider_profile else None
