from rest_framework import serializers

from apps.notifications.models import DeviceToken, NotificationLog


class NotificationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationLog
        fields = (
            "id",
            "channel",
            "event_type",
            "recipient_phone",
            "status",
            "retry_count",
            "order",
            "created_at",
            "sent_at",
        )


class DeviceTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceToken
        fields = ("id", "token", "platform", "is_active", "created_at")
        read_only_fields = ("id", "created_at")
