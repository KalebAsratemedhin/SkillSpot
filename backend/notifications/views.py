from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import Notification, SectionSeen
from .serializers import NotificationSerializer, NotificationMarkReadSerializer


class NotificationListView(generics.ListAPIView):
    """List notifications for the current user (recipient)."""
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            Notification.objects.filter(recipient=self.request.user)
            .select_related('actor')
            .order_by('-created_at')
        )


class NotificationDetailView(generics.RetrieveAPIView, generics.UpdateAPIView):
    """Retrieve a notification or mark it read (PATCH)."""
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_url_kwarg = 'id'
    lookup_field = 'id'

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user).select_related('actor')

    def get_serializer_class(self):
        if self.request.method in ('PATCH', 'PUT'):
            return NotificationMarkReadSerializer
        return NotificationSerializer

    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = NotificationMarkReadSerializer(
            instance,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        instance.read = serializer.validated_data.get('read', instance.read)
        instance.read_at = timezone.now() if instance.read else None
        instance.save(update_fields=['read', 'read_at'])
        from .realtime import broadcast_notification_updated
        broadcast_notification_updated(instance)
        return Response(NotificationSerializer(instance).data)


class NotificationMarkAllReadView(generics.GenericAPIView):
    """Mark all notifications as read for the current user."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        updated = (
            Notification.objects.filter(recipient=request.user, read=False)
            .update(read=True, read_at=timezone.now())
        )
        from .realtime import broadcast_notifications_read, unread_notification_count
        broadcast_notifications_read(request.user.id, marked=updated)
        return Response(
            {
                'marked': updated,
                'unread_count': unread_notification_count(request.user.id),
            },
            status=status.HTTP_200_OK,
        )


class SectionCountsView(generics.GenericAPIView):
    """GET: new-activity counts for the header section dots."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from .realtime import section_counts
        return Response(section_counts(request.user.id))


class SectionSeenView(generics.GenericAPIView):
    """POST: the user opened a section; clear its dot (on every tab)."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, section):
        if section not in SectionSeen.Section.values:
            return Response({'error': 'Unknown section.'}, status=status.HTTP_404_NOT_FOUND)
        SectionSeen.objects.update_or_create(
            user=request.user, section=section, defaults={'seen_at': timezone.now()},
        )
        from .realtime import broadcast_sections
        try:
            counts = broadcast_sections(request.user.id)
        except Exception:  # channel layer down: still answer with fresh counts
            from .realtime import section_counts
            counts = section_counts(request.user.id)
        return Response(counts)
