import uuid

from django.conf import settings
from django.db import models


class VendorCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "vendor categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class VendorStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    SUSPENDED = "suspended", "Suspended"


class Vendor(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vendor_profile",
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        VendorCategory, on_delete=models.PROTECT, related_name="vendors"
    )
    status = models.CharField(
        max_length=20,
        choices=VendorStatus.choices,
        default=VendorStatus.PENDING,
        db_index=True,
    )
    logo_url = models.URLField(blank=True)
    cover_image_url = models.URLField(blank=True)
    phone = models.CharField(max_length=20)
    whatsapp_number = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField()
    area = models.CharField(max_length=100, default="Warri")
    city = models.CharField(max_length=100, default="Warri")
    state = models.CharField(max_length=100, default="Delta")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        help_text="e.g. 0.15 for 15%",
    )
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    rating_count = models.PositiveIntegerField(default=0)
    is_sponsored = models.BooleanField(default=False)
    min_order_amount = models.PositiveIntegerField(default=0, help_text="NGN")
    estimated_prep_minutes = models.PositiveSmallIntegerField(default=30)
    is_open = models.BooleanField(default=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_vendors",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_sponsored", "-average_rating", "name"]
        indexes = [
            models.Index(fields=["status", "is_open"]),
            models.Index(fields=["area", "status"]),
        ]

    def __str__(self):
        return self.name

    @property
    def is_live(self):
        return self.status == VendorStatus.APPROVED and self.is_open
