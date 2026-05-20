from rest_framework import serializers

from apps.menus.models import MenuCategory, MenuItem


class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = (
            "id",
            "name",
            "description",
            "price",
            "image_url",
            "is_available",
            "prep_time_minutes",
            "is_popular",
            "category",
        )


class MenuCategorySerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True, read_only=True)

    class Meta:
        model = MenuCategory
        fields = ("id", "name", "sort_order", "items")


class MenuItemWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = (
            "name",
            "description",
            "price",
            "image_url",
            "category",
            "is_available",
            "prep_time_minutes",
            "is_popular",
            "sort_order",
        )

    def create(self, validated_data):
        validated_data["vendor"] = self.context["vendor"]
        return super().create(validated_data)
