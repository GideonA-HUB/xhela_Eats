from rest_framework import serializers

from apps.orders.models import Order, OrderItem, OrderStatus, Review


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ("id", "menu_item_id", "name", "unit_price", "quantity", "line_total", "special_instructions")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    vendor_name = serializers.CharField(source="vendor.name", read_only=True)
    vendor_slug = serializers.CharField(source="vendor.slug", read_only=True)
    delivery_address_text = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "order_number",
            "status",
            "payment_status",
            "payment_method",
            "vendor",
            "vendor_name",
            "vendor_slug",
            "rider",
            "subtotal",
            "delivery_fee",
            "commission_amount",
            "vendor_payout",
            "rider_payout",
            "platform_fee",
            "total_amount",
            "promo_discount",
            "customer_notes",
            "delivery_address_text",
            "items",
            "created_at",
            "delivered_at",
        )

    def get_delivery_address_text(self, obj):
        addr = obj.delivery_address
        return f"{addr.street}, {addr.area}, {addr.city}"


class CreateOrderSerializer(serializers.Serializer):
    vendor_id = serializers.UUIDField()
    address_id = serializers.UUIDField()
    items = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
    )
    payment_method = serializers.ChoiceField(
        choices=["cod", "paystack", "flutterwave"], default="cod"
    )
    customer_notes = serializers.CharField(required=False, allow_blank=True)
    promo_code = serializers.CharField(required=False, allow_blank=True)
    promo_discount = serializers.IntegerField(required=False, default=0, min_value=0)

    def validate_items(self, value):
        for item in value:
            if "menu_item_id" not in item:
                raise serializers.ValidationError("Each item needs menu_item_id.")
            if item.get("quantity", 1) < 1:
                raise serializers.ValidationError("Quantity must be at least 1.")
        return value


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=OrderStatus.choices)
    notes = serializers.CharField(required=False, allow_blank=True)


class AssignRiderSerializer(serializers.Serializer):
    rider_id = serializers.UUIDField()


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ("id", "order", "vendor", "rating", "comment", "created_at")
        read_only_fields = ("id", "vendor", "created_at")
