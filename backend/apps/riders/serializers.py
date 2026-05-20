from rest_framework import serializers

from apps.orders.serializers import OrderSerializer
from apps.riders.models import PayoutRequest, RiderProfile


class RiderProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(source="user.id", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = RiderProfile
        fields = (
            "id",
            "user_id",
            "phone",
            "full_name",
            "status",
            "is_online",
            "vehicle_type",
            "total_deliveries",
            "total_earnings",
            "current_latitude",
            "current_longitude",
        )
        read_only_fields = ("status", "total_deliveries", "total_earnings")


class RiderLocationSerializer(serializers.Serializer):
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6)


class PayoutRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayoutRequest
        fields = ("id", "amount", "bank_name", "account_number", "status", "created_at")
        read_only_fields = ("id", "status", "created_at")


class RiderOrderSerializer(OrderSerializer):
    pass
