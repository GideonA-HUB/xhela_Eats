from django.urls import path

from apps.notifications.views import (
    NotificationLogListView,
    RegisterDeviceTokenView,
)

urlpatterns = [
    path("admin/notifications/", NotificationLogListView.as_view(), name="admin-notifications"),
    path("devices/register/", RegisterDeviceTokenView.as_view(), name="register-device"),
]
