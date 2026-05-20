from datetime import timedelta

from django.db.models import Count, Sum
from django.utils import timezone

from apps.orders.models import Order, OrderStatus
from apps.riders.models import RiderProfile, RiderStatus
from apps.vendors.models import Vendor, VendorStatus


def _range(period: str):
    now = timezone.now()
    today = now.date()
    if period == "daily":
        start = timezone.make_aware(
            timezone.datetime.combine(today, timezone.datetime.min.time())
        )
        label = today.isoformat()
    elif period == "weekly":
        start = now - timedelta(days=7)
        label = "last_7_days"
    elif period == "monthly":
        start = now - timedelta(days=30)
        label = "last_30_days"
    else:  # annual
        start = now - timedelta(days=365)
        label = "last_365_days"
    return start, now, label


def get_live_metrics():
    today = timezone.now().date()
    today_start = timezone.make_aware(
        timezone.datetime.combine(today, timezone.datetime.min.time())
    )

    orders_today = Order.objects.filter(created_at__gte=today_start)
    delivered_today = orders_today.filter(status=OrderStatus.DELIVERED)

    financials = delivered_today.aggregate(
        gross_revenue=Sum("total_amount"),
        platform_revenue=Sum("platform_fee"),
        vendor_payouts=Sum("vendor_payout"),
        rider_payouts=Sum("rider_payout"),
    )

    return {
        "orders_today": orders_today.count(),
        "delivered_today": delivered_today.count(),
        "pending_orders": Order.objects.filter(status=OrderStatus.PENDING).count(),
        "failed_orders": Order.objects.filter(status=OrderStatus.FAILED_DELIVERY).count(),
        "cancelled_today": orders_today.filter(status=OrderStatus.CANCELLED).count(),
        "active_vendors": Vendor.objects.filter(
            status=VendorStatus.APPROVED, is_open=True
        ).count(),
        "active_riders": RiderProfile.objects.filter(
            is_online=True, status=RiderStatus.APPROVED
        ).count(),
        "total_vendors": Vendor.objects.filter(status=VendorStatus.APPROVED).count(),
        "gross_revenue_today": financials["gross_revenue"] or 0,
        "platform_revenue_today": financials["platform_revenue"] or 0,
        "vendor_payouts_today": financials["vendor_payouts"] or 0,
        "rider_payouts_today": financials["rider_payouts"] or 0,
    }


def get_revenue_chart(days: int = 7):
    results = []
    for i in range(days - 1, -1, -1):
        day = timezone.now().date() - timedelta(days=i)
        day_start = timezone.make_aware(
            timezone.datetime.combine(day, timezone.datetime.min.time())
        )
        day_end = day_start + timedelta(days=1)
        agg = Order.objects.filter(
            status=OrderStatus.DELIVERED,
            delivered_at__gte=day_start,
            delivered_at__lt=day_end,
        ).aggregate(revenue=Sum("total_amount"), orders=Count("id"))
        results.append(
            {
                "date": day.isoformat(),
                "revenue": agg["revenue"] or 0,
                "orders": agg["orders"] or 0,
            }
        )
    return results


def get_period_report(period: str) -> dict:
    """Daily, weekly, monthly, or annual operational report."""
    start, end, label = _range(period)
    orders = Order.objects.filter(created_at__gte=start, created_at__lte=end)
    delivered = orders.filter(status=OrderStatus.DELIVERED)

    agg = delivered.aggregate(
        revenue=Sum("total_amount"),
        platform_fee=Sum("platform_fee"),
        delivery_fees=Sum("delivery_fee"),
        commissions=Sum("commission_amount"),
    )
    by_status = dict(
        orders.values("status").annotate(c=Count("id")).values_list("status", "c")
    )

    return {
        "period": period,
        "label": label,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "total_orders": orders.count(),
        "delivered_orders": delivered.count(),
        "cancelled_orders": orders.filter(status=OrderStatus.CANCELLED).count(),
        "failed_orders": orders.filter(status=OrderStatus.FAILED_DELIVERY).count(),
        "gross_revenue": agg["revenue"] or 0,
        "platform_revenue": agg["platform_fee"] or 0,
        "total_delivery_fees": agg["delivery_fees"] or 0,
        "total_commissions": agg["commissions"] or 0,
        "orders_by_status": by_status,
        "chart": get_revenue_chart(
            days=1 if period == "daily" else (7 if period == "weekly" else 30)
        ),
    }
