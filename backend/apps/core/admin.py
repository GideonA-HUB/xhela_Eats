from django.contrib import admin

from apps.core.models import SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Single panel for all site branding — favicon, logos, PWA icons, etc."""

    fieldsets = (
        (
            "Brand identity",
            {
                "fields": ("site_name", "tagline", "logo_url", "logo_dark_url"),
                "description": "Upload images to Cloudinary, then paste URLs here.",
            },
        ),
        (
            "Browser & app icons",
            {
                "fields": (
                    "favicon_url",
                    "apple_touch_icon_url",
                    "pwa_icon_192_url",
                    "pwa_icon_512_url",
                    "theme_color",
                    "chrome_theme_color",
                ),
                "description": (
                    "Favicon: browser tab. Apple touch: iOS home screen. "
                    "PWA 192/512: Android install & splash screens."
                ),
            },
        ),
        (
            "SEO & sharing",
            {"fields": ("meta_description", "og_image_url")},
        ),
        (
            "Contact & social",
            {
                "fields": (
                    "support_email",
                    "support_phone",
                    "whatsapp_number",
                    "facebook_url",
                    "instagram_url",
                    "twitter_url",
                ),
            },
        ),
        (
            "Customer app homepage",
            {"fields": ("hero_title", "hero_subtitle")},
        ),
        (
            "Payments & delivery (Phase 2)",
            {
                "fields": (
                    "enable_online_payments",
                    "paystack_public_key",
                    "default_delivery_fee",
                ),
            },
        ),
        (
            "Maintenance",
            {"fields": ("maintenance_mode", "maintenance_message")},
        ),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
