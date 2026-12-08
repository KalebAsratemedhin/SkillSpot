"""
Signal handlers that keep cached responses (see skillspot.cache) fresh.

Each handler maps a write to the cached data that shows it:
  list namespaces  -> bump()                (job browse, provider directory, tags)
  job pages        -> invalidate_jobs()     (job detail, incl. activity summary)
  provider pages   -> invalidate_providers() (public provider profile + work history)

Bulk queryset .update() calls skip signals. The one that matters today, the
earnings credit in payments.services.complete_payment, is covered by the
Payment post_save handler below (same transaction, invalidated on commit).
"""
from django.contrib.auth import get_user_model
from django.db.models.signals import m2m_changed, post_delete, post_save

from skillspot import cache as rc

M2M_WRITE_ACTIONS = {'post_add', 'post_remove', 'post_clear'}


def _ids(qs, field):
    return list(qs.values_list(field, flat=True))


def connect():
    from contracts.models import Contract, TimeEntry
    from jobs.models import Job, JobApplication, JobInvitation
    from payments.models import Payment
    from profiles.models import Experience, Profile, ServiceProviderProfile, Tag
    from ratings.models import Rating

    User = get_user_model()

    def on(models, handler, signals=(post_save, post_delete)):
        for model in models:
            for signal in signals:
                signal.connect(handler, sender=model, weak=False,
                               dispatch_uid=f'cache:{handler.__name__}:{model.__name__}:{id(signal)}')

    def jobs_of_client(user_id):
        return _ids(Job.objects.filter(client_id=user_id), 'id')

    # ---- Jobs ------------------------------------------------------------- #
    def job_changed(sender, instance, **kwargs):
        rc.bump(rc.JOBS)
        rc.invalidate_jobs(instance.pk)
        if kwargs.get('signal') is post_save:
            # Work-history items on provider pages show the job title.
            rc.invalidate_providers(*_ids(Contract.objects.filter(job_id=instance.pk), 'provider_id'))
    on([Job], job_changed)

    def job_skills_changed(sender, instance, action, reverse, pk_set, **kwargs):
        if action not in M2M_WRITE_ACTIONS:
            return
        rc.bump(rc.JOBS)
        rc.invalidate_jobs(*(list(pk_set or []) if reverse else [instance.pk]))
    m2m_changed.connect(job_skills_changed, sender=Job.required_skills.through,
                        weak=False, dispatch_uid='cache:job_skills')

    def application_changed(sender, instance, **kwargs):
        rc.bump(rc.JOBS)  # applications_count on browse cards
        rc.invalidate_jobs(instance.job_id)
    on([JobApplication], application_changed)

    def invitation_changed(sender, instance, **kwargs):
        rc.invalidate_jobs(instance.job_id)  # activity summary (detail only)
    on([JobInvitation], invitation_changed)

    # ---- Contracts, time, payments ---------------------------------------- #
    def contract_changed(sender, instance, **kwargs):
        rc.invalidate_jobs(instance.job_id)  # "hires" in activity summary
        rc.invalidate_providers(instance.provider_id)
    on([Contract], contract_changed)

    def time_entry_changed(sender, instance, **kwargs):
        rc.invalidate_providers(instance.provider_id)  # hourly work-item amounts
    on([TimeEntry], time_entry_changed)

    def payment_changed(sender, instance, **kwargs):
        if instance.status == Payment.PaymentStatus.COMPLETED:
            rc.invalidate_providers(instance.recipient_id)
    on([Payment], payment_changed, signals=(post_save,))

    # ---- Ratings ---------------------------------------------------------- #
    def rating_changed(sender, instance, **kwargs):
        rc.bump(rc.JOBS, rc.PROVIDERS)
        rc.invalidate_providers(instance.rated_user_id)
        rc.invalidate_jobs(*jobs_of_client(instance.rated_user_id))  # client_rating
    on([Rating], rating_changed)

    # ---- People ----------------------------------------------------------- #
    def person_changed(user_id):
        rc.bump(rc.JOBS, rc.PROVIDERS)
        rc.invalidate_providers(
            user_id,
            # Reviews this user left show their name on those providers' pages.
            *_ids(Rating.objects.filter(rater_id=user_id), 'rated_user_id'),
        )
        rc.invalidate_jobs(*jobs_of_client(user_id))

    def user_changed(sender, instance, **kwargs):
        update_fields = kwargs.get('update_fields')
        if update_fields and set(update_fields) <= {'last_login'}:
            return  # every sign-in; nothing public changes
        if kwargs.get('created'):
            return  # nothing cached can reference a brand-new user yet
        person_changed(instance.pk)
    on([User], user_changed)

    def profile_changed(sender, instance, **kwargs):
        if kwargs.get('created'):
            return
        person_changed(instance.user_id)
    on([Profile], profile_changed)

    def provider_profile_changed(sender, instance, **kwargs):
        rc.bump(rc.PROVIDERS)
        rc.invalidate_providers(
            *_ids(Profile.objects.filter(pk=instance.profile_id), 'user_id')
        )
    on([ServiceProviderProfile], provider_profile_changed)

    def provider_tags_changed(sender, instance, action, reverse, pk_set, **kwargs):
        if action not in M2M_WRITE_ACTIONS:
            return
        rc.bump(rc.PROVIDERS)
        spp_ids = list(pk_set or []) if reverse else [instance.pk]
        rc.invalidate_providers(
            *_ids(ServiceProviderProfile.objects.filter(pk__in=spp_ids), 'profile__user_id')
        )
    for field in ('skills', 'languages', 'certifications'):
        m2m_changed.connect(
            provider_tags_changed,
            sender=getattr(ServiceProviderProfile, field).through,
            weak=False,
            dispatch_uid=f'cache:provider_{field}',
        )

    def experience_changed(sender, instance, **kwargs):
        rc.invalidate_providers(
            *_ids(ServiceProviderProfile.objects.filter(pk=instance.provider_id), 'profile__user_id')
        )
    on([Experience], experience_changed)

    # ---- Tags ------------------------------------------------------------- #
    def tag_changed(sender, instance, **kwargs):
        # Tag names appear on job cards and provider cards too. Detail pages
        # pick up renames when their TTL lapses (renames are rare admin edits).
        rc.bump(rc.TAGS, rc.JOBS, rc.PROVIDERS)
    on([Tag], tag_changed)
