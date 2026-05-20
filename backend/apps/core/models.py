import uuid

from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class SiteSettings(models.Model):
    """
    Singleton site configuration — manage branding & PWA assets from Django Admin.
    Only one row (pk=1) should exist.
    """

    SINGLETON_PK = 1

    # Brand identity
    site_name = models.CharField(max_length=120, default="DexiRush")
    tagline = models.CharField(max_length=255, default="Warri's premium food delivery")
    logo_url = models.URLField(
        blank=True,
        help_text="Main logo (header). Upload to Cloudinary and paste URL.",
    )
    logo_dark_url = models.URLField(
        blank=True,
        help_text="Logo for dark backgrounds (optional).",
    )

    # Browser & PWA icons
    favicon_url = models.URLField(
        blank=True,
        help_text="Favicon (.ico or .png, 32×32 recommended).",
    )
    apple_touch_icon_url = models.URLField(
        blank=True,
        help_text="Apple touch icon (180×180 PNG).",
    )
    pwa_icon_192_url = models.URLField(
        blank=True,
        help_text="PWA / Android icon 192×192.",
    )
    pwa_icon_512_url = models.URLField(
        blank=True,
        help_text="PWA splash / maskable icon 512×512.",
    )
    chrome_theme_color = models.CharField(
        max_length=7,
        default="#f5b800",
        help_text="Browser chrome theme (hex). Primary golden yellow.",
    )
    theme_color = models.CharField(max_length=7, default="#f5b800")

    # SEO & social
    meta_description = models.TextField(
        max_length=320,
        default="Order food from top restaurants in Warri. Fast delivery, live tracking.",
    )
    og_image_url = models.URLField(blank=True, help_text="Open Graph share image (1200×630).")

    # Contact
    support_email = models.EmailField(blank=True, default="support@dexirush.com")
    support_phone = models.CharField(max_length=20, blank=True, default="08000000000")
    whatsapp_number = models.CharField(max_length=20, blank=True)

    # Social links
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)

    # Marketing copy (customer app)
    hero_title = models.CharField(
        max_length=200,
        default="Fast food. Trusted logistics.",
    )
    hero_subtitle = models.TextField(
        default="Order from Chicken Republic, Genesis & local favourites — delivered across Warri.",
    )

    # Operations
    maintenance_mode = models.BooleanField(
        default=False,
        help_text="When enabled, customer app shows maintenance message.",
    )
    maintenance_message = models.CharField(
        max_length=500,
        blank=True,
        default="We're upgrading DexiRush. Back shortly!",
    )

    # Payments (Phase 2) — public key only; secret stays in env
    enable_online_payments = models.BooleanField(default=False)
    paystack_public_key = models.CharField(max_length=120, blank=True)
    default_delivery_fee = models.PositiveIntegerField(default=800, help_text="NGN")

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        self.pk = self.SINGLETON_PK
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevent deletion of singleton

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=cls.SINGLETON_PK)
        return obj
