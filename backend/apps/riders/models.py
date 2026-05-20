import uuid

from django.conf import settings
from django.db import models


class RiderStatus(models.TextChoices):
    PENDING = "pending", "Pending Approval"
    APPROVED = "approved", "Approved"
    SUSPENDED = "suspended", "Suspended"


class RiderProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rider_profile",
    )
    status = models.CharField(
        max_length=20,
        choices=RiderStatus.choices,
        default=RiderStatus.PENDING,
        db_index=True,
    )
    is_online = models.BooleanField(default=False, db_index=True)
    vehicle_type = models.CharField(max_length=50, default="motorcycle")
    license_number = models.CharField(max_length=50, blank=True)
    id_document_url = models.URLField(blank=True)
    license_document_url = models.URLField(blank=True)
    current_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    current_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    total_deliveries = models.PositiveIntegerField(default=0)
    total_earnings = models.PositiveIntegerField(default=0, help_text="NGN")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["status", "is_online"])]

    def __str__(self):
        return f"Rider: {self.user.phone}"


class PayoutRequest(models.Model):
    class PayoutStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        PAID = "paid", "Paid"
        REJECTED = "rejected", "Rejected"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    rider = models.ForeignKey(RiderProfile, on_delete=models.CASCADE, related_name="payouts")
    amount = models.PositiveIntegerField()
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=PayoutStatus.choices,
        default=PayoutStatus.PENDING,
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_payouts",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
