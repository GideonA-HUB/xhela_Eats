from django.contrib import admin

from apps.payments.models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ("reference", "order", "provider", "amount", "status", "created_at")
    list_filter = ("provider", "status")
    search_fields = ("reference", "order__order_number")
    readonly_fields = ("metadata", "provider_reference", "completed_at")
