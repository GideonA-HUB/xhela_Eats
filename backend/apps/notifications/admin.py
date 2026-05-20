from django.contrib import admin

from apps.notifications.models import DeviceToken, NotificationLog


@admin.register(DeviceToken)
class DeviceTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "platform", "is_active", "created_at")
    list_filter = ("platform", "is_active")
    search_fields = ("user__phone", "token")


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("event_type", "channel", "recipient_phone", "status", "retry_count", "created_at")
    list_filter = ("channel", "status", "event_type")
    search_fields = ("recipient_phone", "message")
    readonly_fields = ("payload", "external_id", "error_message")
