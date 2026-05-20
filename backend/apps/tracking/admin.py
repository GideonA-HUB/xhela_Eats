from django.contrib import admin

from apps.tracking.models import DeliveryTracking


@admin.register(DeliveryTracking)
class DeliveryTrackingAdmin(admin.ModelAdmin):
    list_display = ("order", "rider", "latitude", "longitude", "recorded_at")
    list_filter = ("recorded_at",)
