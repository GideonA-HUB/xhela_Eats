from django.contrib import admin

from apps.orders.models import Order, OrderItem, OrderStatusLog, Review


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("menu_item_id", "name", "unit_price", "quantity", "line_total")


class OrderStatusLogInline(admin.TabularInline):
    model = OrderStatusLog
    extra = 0
    readonly_fields = ("from_status", "to_status", "changed_by", "notes", "created_at")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "customer",
        "vendor",
        "status",
        "total_amount",
        "payment_status",
        "created_at",
    )
    list_filter = ("status", "payment_status", "payment_method", "vendor")
    search_fields = ("order_number", "customer__phone", "vendor__name")
    readonly_fields = (
        "order_number",
        "subtotal",
        "delivery_fee",
        "commission_rate",
        "commission_amount",
        "vendor_payout",
        "rider_payout",
        "platform_fee",
        "total_amount",
    )
    inlines = [OrderItemInline, OrderStatusLogInline]
    raw_id_fields = ("customer", "vendor", "rider", "delivery_address")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("vendor", "customer", "rating", "created_at")
    list_filter = ("rating",)
