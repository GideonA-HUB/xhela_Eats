from rest_framework import serializers

from apps.tracking.models import DeliveryTracking


class DeliveryTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryTracking
        fields = ("latitude", "longitude", "recorded_at")
