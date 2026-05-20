from django.contrib import admin
from django.utils import timezone

from apps.vendors.models import Vendor, VendorCategory, VendorStatus


@admin.register(VendorCategory)
class VendorCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.action(description="Approve selected vendors")
def approve_vendors(modeladmin, request, queryset):
    queryset.update(
        status=VendorStatus.APPROVED,
        approved_at=timezone.now(),
        approved_by=request.user,
    )


@admin.action(description="Suspend selected vendors")
def suspend_vendors(modeladmin, request, queryset):
    queryset.update(status=VendorStatus.SUSPENDED)


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "status",
        "area",
        "phone",
        "commission_rate",
        "is_open",
        "average_rating",
        "created_at",
    )
    list_filter = ("status", "area", "category", "is_open", "is_sponsored")
    search_fields = ("name", "phone", "owner__phone", "slug")
    readonly_fields = ("approved_at", "approved_by", "average_rating", "rating_count")
    actions = [approve_vendors, suspend_vendors]
    prepopulated_fields = {"slug": ("name",)}
