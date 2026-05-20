from django.contrib import admin

from apps.riders.models import PayoutRequest, RiderProfile


@admin.register(RiderProfile)
class RiderProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "status", "is_online", "vehicle_type", "total_deliveries", "total_earnings")
    list_filter = ("status", "is_online")
    search_fields = ("user__phone", "license_number")


@admin.register(PayoutRequest)
class PayoutRequestAdmin(admin.ModelAdmin):
    list_display = ("rider", "amount", "status", "created_at")
    list_filter = ("status",)
