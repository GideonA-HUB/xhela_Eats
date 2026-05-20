from rest_framework import serializers

from apps.vendors.models import Vendor, VendorCategory


class VendorCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorCategory
        fields = ("id", "name", "slug", "icon")


class VendorListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Vendor
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "category",
            "category_name",
            "logo_url",
            "cover_image_url",
            "area",
            "average_rating",
            "rating_count",
            "estimated_prep_minutes",
            "min_order_amount",
            "is_sponsored",
            "is_open",
        )


class VendorDetailSerializer(VendorListSerializer):
    class Meta(VendorListSerializer.Meta):
        fields = VendorListSerializer.Meta.fields + (
            "address",
            "city",
            "phone",
            "latitude",
            "longitude",
        )


class VendorOnboardingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = (
            "name",
            "slug",
            "description",
            "category",
            "logo_url",
            "cover_image_url",
            "phone",
            "whatsapp_number",
            "email",
            "address",
            "area",
            "latitude",
            "longitude",
        )

    def create(self, validated_data):
        from django.conf import settings

        user = self.context["request"].user
        validated_data["owner"] = user
        validated_data["commission_rate"] = settings.DEFAULT_COMMISSION_RATE
        if not validated_data.get("whatsapp_number"):
            validated_data["whatsapp_number"] = validated_data["phone"]
        return super().create(validated_data)


class VendorAdminSerializer(serializers.ModelSerializer):
    owner_phone = serializers.CharField(source="owner.phone", read_only=True)

    class Meta:
        model = Vendor
        fields = (
            "id",
            "name",
            "slug",
            "status",
            "owner_phone",
            "phone",
            "whatsapp_number",
            "area",
            "commission_rate",
            "is_open",
            "average_rating",
            "created_at",
        )
