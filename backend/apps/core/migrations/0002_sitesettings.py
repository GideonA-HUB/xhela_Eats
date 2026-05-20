# Generated manually for Phase 2

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="SiteSettings",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("site_name", models.CharField(default="DexiRush", max_length=120)),
                ("tagline", models.CharField(default="Warri's premium food delivery", max_length=255)),
                ("logo_url", models.URLField(blank=True)),
                ("logo_dark_url", models.URLField(blank=True)),
                ("favicon_url", models.URLField(blank=True)),
                ("apple_touch_icon_url", models.URLField(blank=True)),
                ("pwa_icon_192_url", models.URLField(blank=True)),
                ("pwa_icon_512_url", models.URLField(blank=True)),
                ("chrome_theme_color", models.CharField(default="#f5b800", max_length=7)),
                ("theme_color", models.CharField(default="#f5b800", max_length=7)),
                ("meta_description", models.TextField(default="Order food from top restaurants in Warri. Fast delivery, live tracking.", max_length=320)),
                ("og_image_url", models.URLField(blank=True)),
                ("support_email", models.EmailField(blank=True, default="support@dexirush.com")),
                ("support_phone", models.CharField(blank=True, default="08000000000", max_length=20)),
                ("whatsapp_number", models.CharField(blank=True, max_length=20)),
                ("facebook_url", models.URLField(blank=True)),
                ("instagram_url", models.URLField(blank=True)),
                ("twitter_url", models.URLField(blank=True)),
                ("hero_title", models.CharField(default="Fast food. Trusted logistics.", max_length=200)),
                ("hero_subtitle", models.TextField(default="Order from Chicken Republic, Genesis & local favourites — delivered across Warri.")),
                ("maintenance_mode", models.BooleanField(default=False)),
                ("maintenance_message", models.CharField(blank=True, default="We're upgrading DexiRush. Back shortly!", max_length=500)),
                ("enable_online_payments", models.BooleanField(default=False)),
                ("paystack_public_key", models.CharField(blank=True, max_length=120)),
                ("default_delivery_fee", models.PositiveIntegerField(default=800)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Site settings",
                "verbose_name_plural": "Site settings",
            },
        ),
    ]
