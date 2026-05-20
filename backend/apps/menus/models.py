import uuid

from django.db import models

from apps.vendors.models import Vendor


class MenuCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name="menu_categories")
    name = models.CharField(max_length=100)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "menu categories"
        ordering = ["sort_order", "name"]
        unique_together = [("vendor", "name")]

    def __str__(self):
        return f"{self.vendor.name} — {self.name}"


class MenuItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name="menu_items")
    category = models.ForeignKey(
        MenuCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="items"
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.PositiveIntegerField(help_text="Price in NGN (kobo not used)")
    image_url = models.URLField(blank=True)
    is_available = models.BooleanField(default=True, db_index=True)
    prep_time_minutes = models.PositiveSmallIntegerField(default=15)
    is_popular = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]
        indexes = [models.Index(fields=["vendor", "is_available"])]

    def __str__(self):
        return f"{self.name} — ₦{self.price}"
