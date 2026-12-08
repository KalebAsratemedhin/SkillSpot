from django.urls import path
from .views import (
    NotificationListView,
    NotificationDetailView,
    NotificationMarkAllReadView,
    SectionCountsView,
    SectionSeenView,
)

app_name = 'notifications'

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification_list'),
    path('mark-all-read/', NotificationMarkAllReadView.as_view(), name='notification_mark_all_read'),
    path('sections/', SectionCountsView.as_view(), name='notification_sections'),
    path('sections/<str:section>/seen/', SectionSeenView.as_view(), name='notification_section_seen'),
    path('<uuid:id>/', NotificationDetailView.as_view(), name='notification_detail'),
]







