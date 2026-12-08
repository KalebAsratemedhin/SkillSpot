from rest_framework import serializers
from profiles.badges import badge_of
from django.contrib.auth import get_user_model
from .models import Job, JobApplication, JobInvitation
from profiles.models import Tag
from profiles.serializers import TagSerializer
from ratings.models import Rating

User = get_user_model()


class JobLocationSerializer(serializers.Serializer):
    """Map coordinates for a job. Null when either coordinate is missing."""

    latitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, required=False, allow_null=True
    )
    longitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, required=False, allow_null=True
    )

    def validate(self, attrs):
        lat = attrs.get('latitude', serializers.empty)
        lng = attrs.get('longitude', serializers.empty)
        # Treat partial updates carefully in parent; here require both or neither when provided
        if lat is serializers.empty and lng is serializers.empty:
            return attrs
        has_lat = lat is not serializers.empty and lat is not None
        has_lng = lng is not serializers.empty and lng is not None
        if has_lat != has_lng:
            raise serializers.ValidationError(
                'location requires both latitude and longitude, or both null.'
            )
        return attrs


def _job_location_payload(job):
    if job.latitude is None or job.longitude is None:
        return None
    # Strings keep DecimalField precision and stay JSON-safe for clients.
    return {
        'latitude': f'{job.latitude:.6f}',
        'longitude': f'{job.longitude:.6f}',
    }


def _apply_location_attrs(attrs, location_data):
    """Merge nested location into latitude/longitude model fields."""
    if location_data is None:
        attrs['latitude'] = None
        attrs['longitude'] = None
        return attrs
    if 'latitude' in location_data:
        attrs['latitude'] = location_data.get('latitude')
    if 'longitude' in location_data:
        attrs['longitude'] = location_data.get('longitude')
    return attrs


def my_application_payload(application):
    """The requesting provider's own application, as shown on a job (or None)."""
    if application is None:
        return None
    return {
        'id': str(application.id),
        'status': application.status,
        'cover_letter': application.cover_letter or '',
        'proposed_rate': (
            str(application.proposed_rate)
            if application.proposed_rate is not None
            else None
        ),
        'applied_at': application.applied_at,
    }


class JobSerializer(serializers.ModelSerializer):
    client_email = serializers.EmailField(source='client.email', read_only=True)
    client_name = serializers.SerializerMethodField()
    client_profile = serializers.SerializerMethodField()
    client_rating = serializers.SerializerMethodField()
    my_application = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()
    required_skills = TagSerializer(many=True, read_only=True)
    skill_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.filter(category=Tag.TagCategory.SKILL),
        write_only=True,
        required=False,
        source='required_skills'
    )
    applications_count = serializers.SerializerMethodField()
    accepted_applications_count = serializers.SerializerMethodField()
    activity_summary = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = (
            'id', 'client', 'client_email', 'client_name', 'client_profile',
            'client_rating', 'my_application', 'title', 'description',
            'budget_min', 'budget_max', 'currency', 'address', 'location',
            'is_remote', 'status', 'payment_schedule', 'required_skills',
            'skill_ids', 'deadline', 'applications_count',
            'accepted_applications_count', 'activity_summary', 'created_at', 'updated_at', 'closed_at'
        )
        read_only_fields = (
            'id', 'client', 'client_profile', 'client_rating', 'my_application',
            'location', 'created_at', 'updated_at', 'closed_at',
        )

    def get_location(self, obj):
        return _job_location_payload(obj)

    def get_client_name(self, obj):
        if hasattr(obj.client, 'profile') and obj.client.profile:
            return obj.client.profile.full_name
        return obj.client.email

    def get_client_profile(self, obj):
        client = obj.client
        profile = getattr(client, 'profile', None)
        request = self.context.get('request')
        authenticated = bool(
            request and getattr(request.user, 'is_authenticated', False)
        )
        avatar = None
        location = ''
        member_since = client.date_joined
        # Never fall back to email for public display names
        full_name = ''

        if profile is not None:
            if profile.first_name or profile.last_name:
                full_name = f'{profile.first_name} {profile.last_name}'.strip()
            location = profile.location or ''
            member_since = profile.created_at
            if profile.avatar:
                from profiles.serializers import media_url
                avatar = media_url(profile.avatar, request)

        if not full_name and authenticated:
            full_name = client.email

        data = {
            'id': str(client.id),
            'full_name': full_name,
            'avatar': avatar,
            'location': location,
            'member_since': member_since,
        }
        # Email only for authenticated viewers (private)
        data['email'] = client.email if authenticated else None
        return data

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        authenticated = bool(
            request and getattr(request.user, 'is_authenticated', False)
        )
        if not authenticated:
            data['client_email'] = None
            # Prefer non-email client_name for guests
            profile = getattr(instance.client, 'profile', None)
            if profile and (profile.first_name or profile.last_name):
                data['client_name'] = f'{profile.first_name} {profile.last_name}'.strip()
            else:
                data['client_name'] = data.get('client_profile', {}).get('full_name') or ''
        return data

    def get_client_rating(self, obj):
        stats = Rating.calculate_average_rating(
            obj.client,
            rating_type=Rating.RatingType.PROVIDER_TO_CLIENT,
        )
        count = stats['count'] or 0
        if count == 0:
            return {'average': None, 'count': 0}
        return {'average': stats['average'], 'count': count}

    def get_my_application(self, obj):
        request = self.context.get('request')
        if not request or not getattr(request.user, 'is_authenticated', False):
            return None

        user = request.user
        if obj.client_id == user.id:
            return None
        if user.user_type not in ['PROVIDER', 'BOTH']:
            return None

        apps = getattr(obj, '_my_applications', None)
        if apps is not None:
            application = apps[0] if apps else None
        else:
            prefetched = getattr(obj, '_prefetched_objects_cache', {}).get('applications')
            if prefetched is not None:
                application = next((a for a in prefetched if a.provider_id == user.id), None)
            else:
                application = obj.applications.filter(provider=user).first()

        return my_application_payload(application)

    def get_applications_count(self, obj):
        annotated = getattr(obj, '_applications_count', None)
        if annotated is not None:
            return annotated
        return obj.applications.count()

    def get_accepted_applications_count(self, obj):
        annotated = getattr(obj, '_accepted_applications_count', None)
        if annotated is not None:
            return annotated
        return obj.applications.filter(status=JobApplication.ApplicationStatus.ACCEPTED).count()

    def get_activity_summary(self, obj):
        """
        Hiring activity counts for the job page (counts only, safe for anyone who can see the job).
        Skipped in lists to avoid extra queries per row.

        interviews: providers in the interview stage, via an accepted proposal or an accepted invite.
        hires: contracts on this job that were signed (active or completed).
        """
        if self.parent is not None:
            return None
        from contracts.models import Contract

        accepted_app_providers = set(
            obj.applications.filter(status=JobApplication.ApplicationStatus.ACCEPTED)
            .values_list('provider_id', flat=True)
        )
        accepted_invite_providers = set(
            obj.invitations.filter(status='ACCEPTED').values_list('provider_id', flat=True)
        )
        return {
            'proposals': obj.applications.count(),
            'invites': obj.invitations.count(),
            'interviews': len(accepted_app_providers | accepted_invite_providers),
            'hires': Contract.objects.filter(
                job=obj,
                status__in=[Contract.ContractStatus.ACTIVE, Contract.ContractStatus.COMPLETED],
            ).values('provider_id').distinct().count(),
        }


class JobCreateSerializer(serializers.ModelSerializer):
    skill_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.filter(category=Tag.TagCategory.SKILL),
        required=False,
        source='required_skills'
    )
    address = serializers.CharField(required=False, allow_blank=True, default='')
    location = JobLocationSerializer(required=False, allow_null=True, write_only=True)

    class Meta:
        model = Job
        fields = (
            'id', 'title', 'description', 'budget_min', 'budget_max',
            'currency', 'address', 'location', 'is_remote', 'status',
            'payment_schedule', 'required_skills', 'skill_ids', 'deadline',
        )
        read_only_fields = ('id',)

    def validate(self, attrs):
        budget_min = attrs.get('budget_min')
        budget_max = attrs.get('budget_max')

        if budget_min and budget_max and budget_min > budget_max:
            raise serializers.ValidationError({
                'budget_max': 'Maximum budget must be greater than or equal to minimum budget.'
            })

        location = attrs.pop('location', serializers.empty)
        if location is not serializers.empty:
            _apply_location_attrs(attrs, location)

        return attrs

    def to_representation(self, instance):
        return JobSerializer(instance, context=self.context).data


class JobApplicationSerializer(serializers.ModelSerializer):
    provider_email = serializers.EmailField(source='provider.email', read_only=True)
    provider_name = serializers.SerializerMethodField()
    provider_summary = serializers.SerializerMethodField()
    job_title = serializers.CharField(source='job.title', read_only=True)
    job_client = serializers.UUIDField(source='job.client.id', read_only=True)

    class Meta:
        model = JobApplication
        fields = (
            'id', 'job', 'job_title', 'job_client', 'provider', 'provider_email',
            'provider_name', 'provider_summary', 'cover_letter', 'proposed_rate',
            'status', 'applied_at', 'reviewed_at'
        )
        read_only_fields = (
            'id', 'provider', 'provider_summary', 'status', 'applied_at', 'reviewed_at'
        )

    def get_provider_name(self, obj):
        profile = getattr(obj.provider, 'profile', None)
        if profile and (profile.first_name or profile.last_name):
            return f'{profile.first_name} {profile.last_name}'.strip()
        if profile:
            return profile.full_name
        return obj.provider.email

    def get_provider_summary(self, obj):
        provider = obj.provider
        profile = getattr(provider, 'profile', None)
        provider_profile = getattr(profile, 'provider_profile', None) if profile else None
        request = self.context.get('request')

        full_name = ''
        avatar = None
        location = ''
        hourly_rate = None
        is_verified = False
        rating_avg = None
        rating_count = 0

        if profile is not None:
            if profile.first_name or profile.last_name:
                full_name = f'{profile.first_name} {profile.last_name}'.strip()
            else:
                full_name = profile.full_name if profile.full_name != provider.email else ''
            location = profile.location or ''
            is_verified = bool(profile.is_verified)
            if profile.avatar:
                from profiles.serializers import media_url
                avatar = media_url(profile.avatar, request)

        if provider_profile is not None:
            hourly_rate = (
                str(provider_profile.hourly_rate)
                if provider_profile.hourly_rate is not None
                else None
            )
            # Stored stats (kept current by Rating.save/delete): no per-row query.
            rating_count = provider_profile.rating_count or 0
            if rating_count:
                rating_avg = float(provider_profile.average_rating)

        return {
            'user_id': str(provider.id),
            'full_name': full_name,
            'avatar': avatar,
            'location': location,
            'hourly_rate': hourly_rate,
            'is_verified': is_verified,
            'badge': badge_of(provider),
            'rating': {
                'average': rating_avg,
                'count': rating_count,
            },
        }


class JobApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ('cover_letter', 'proposed_rate')

    def validate(self, attrs):
        job = self.context['job']
        provider = self.context['provider']

        if JobApplication.objects.filter(job=job, provider=provider).exists():
            raise serializers.ValidationError('You have already applied to this job.')

        if JobInvitation.objects.filter(job=job, provider=provider).exists():
            raise serializers.ValidationError(
                'You have been invited to this job. Please check your invitations and accept or decline there instead of applying.'
            )

        if job.status != Job.JobStatus.OPEN:
            raise serializers.ValidationError('This job is not open for applications.')

        proposed = attrs.get('proposed_rate')
        if proposed is None:
            raise serializers.ValidationError({
                'proposed_rate': 'Proposed rate is required.',
            })
        if proposed < 0:
            raise serializers.ValidationError({
                'proposed_rate': 'Proposed rate cannot be negative.',
            })

        ceiling = job.budget_max if job.budget_max is not None else job.budget_min
        if ceiling is not None and proposed > ceiling:
            schedule = getattr(job, 'payment_schedule', None)
            suffix = '/hr' if schedule == Job.PaymentSchedule.HOURLY else ''
            raise serializers.ValidationError({
                'proposed_rate': (
                    f'Proposed rate cannot exceed the client budget of Br {ceiling}{suffix}.'
                ),
            })

        return attrs


class JobInvitationSerializer(serializers.ModelSerializer):
    client_email = serializers.EmailField(source='client.email', read_only=True)
    client_name = serializers.SerializerMethodField()
    provider_email = serializers.EmailField(source='provider.email', read_only=True)
    provider_name = serializers.SerializerMethodField()
    job_title = serializers.CharField(source='job.title', read_only=True, allow_null=True)
    client_avatar = serializers.SerializerMethodField()
    provider_avatar = serializers.SerializerMethodField()
    provider_badge = serializers.SerializerMethodField()
    job_summary = serializers.SerializerMethodField()

    class Meta:
        model = JobInvitation
        fields = (
            'id', 'job', 'job_title', 'job_summary', 'client', 'client_email', 'client_name',
            'client_avatar', 'provider', 'provider_email', 'provider_name', 'provider_avatar',
            'provider_badge', 'message', 'status', 'invited_at', 'responded_at'
        )
        read_only_fields = ('id', 'client', 'status', 'invited_at', 'responded_at')

    def get_client_name(self, obj):
        if hasattr(obj.client, 'profile') and obj.client.profile:
            return obj.client.profile.full_name
        return obj.client.email

    def get_provider_name(self, obj):
        if hasattr(obj.provider, 'profile') and obj.provider.profile:
            return obj.provider.profile.full_name
        return obj.provider.email

    def _avatar(self, user):
        from profiles.serializers import _absolute_avatar
        return _absolute_avatar(self.context.get('request'), getattr(user, 'profile', None))

    def get_client_avatar(self, obj):
        return self._avatar(obj.client)

    def get_provider_avatar(self, obj):
        return self._avatar(obj.provider)

    def get_provider_badge(self, obj):
        return badge_of(obj.provider)

    def get_job_summary(self, obj):
        """Enough of the job to render an invitation card without fetching the job."""
        job = obj.job
        if job is None:
            return None
        return {
            'title': job.title,
            'status': job.status,
            'budget_min': float(job.budget_min) if job.budget_min is not None else None,
            'budget_max': float(job.budget_max) if job.budget_max is not None else None,
            'payment_schedule': job.payment_schedule,
            'address': job.address or '',
            'required_skills': [
                {'id': str(s.id), 'name': s.name} for s in job.required_skills.all()
            ],
        }


class JobInvitationCreateSerializer(serializers.ModelSerializer):
    provider = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(user_type__in=['PROVIDER', 'BOTH']),
        required=False,
        allow_null=True
    )
    provider_email = serializers.EmailField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = JobInvitation
        fields = ('job', 'provider', 'provider_email', 'message')

    def validate(self, attrs):
        client = self.context['client']
        provider = attrs.get('provider')
        provider_email = (attrs.pop('provider_email', None) or '').strip()
        job = attrs.get('job')

        if provider_email and not provider:
            try:
                user = User.objects.get(email__iexact=provider_email)
                provider = user
                attrs['provider'] = provider
            except User.DoesNotExist:
                raise serializers.ValidationError({
                    'provider_email': 'No user found with this email.'
                })

        if not provider:
            raise serializers.ValidationError({
                'provider': 'Provider or provider_email is required.'
            })

        if provider.user_type not in ['PROVIDER', 'BOTH']:
            raise serializers.ValidationError({
                'provider': 'User must be a service provider.',
                'provider_email': 'This user is not registered as a provider.'
            })

        if job and job.client != client:
            raise serializers.ValidationError({
                'job': 'You can only invite providers to your own jobs.'
            })

        if JobInvitation.objects.filter(
            client=client,
            provider=provider,
            job=job if job else None,
            status=JobInvitation.InvitationStatus.PENDING
        ).exists():
            raise serializers.ValidationError({
                'provider_email': 'An invitation has already been sent to this provider for this job.'
            })

        return attrs
