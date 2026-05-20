from rest_framework import serializers

from apps.core.models import SiteSettings


class SiteSettingsPublicSerializer(serializers.ModelSerializer):
    """Public-safe fields for customer app & PWA manifest."""

    class Meta:
        model = SiteSettings
        fields = (
            "site_name",
            "tagline",
            "logo_url",
            "logo_dark_url",
            "favicon_url",
            "apple_touch_icon_url",
            "pwa_icon_192_url",
            "pwa_icon_512_url",
            "theme_color",
            "chrome_theme_color",
            "meta_description",
            "og_image_url",
            "support_email",
            "support_phone",
            "whatsapp_number",
            "facebook_url",
            "instagram_url",
            "twitter_url",
            "hero_title",
            "hero_subtitle",
            "maintenance_mode",
            "maintenance_message",
            "enable_online_payments",
            "paystack_public_key",
            "default_delivery_fee",
        )
