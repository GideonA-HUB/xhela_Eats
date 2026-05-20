from django.conf import settings
from django.utils import timezone

from apps.notifications.models import NotificationChannel, NotificationLog, NotificationStatus
from apps.notifications.services.sms_service import SMSService
from apps.notifications.services.whatsapp_service import WhatsAppService
from apps.orders.models import Order


def _build_order_message(order: Order) -> str:
    items_summary = ", ".join(
        f"{i.quantity}x {i.name}" for i in order.items.all()[:5]
    )
    return (
        f"🛵 *{settings.PLATFORM_NAME} New Order*\n\n"
        f"Order: #{order.order_number}\n"
        f"Items: {items_summary}\n"
        f"Total: ₦{order.total_amount:,}\n"
        f"Payout: ₦{order.vendor_payout:,}\n\n"
        f"Open dashboard: {settings.VENDOR_DASHBOARD_URL}/orders\n"
        f"Respond within {settings.VENDOR_RESPONSE_TIMEOUT_MINUTES} minutes."
    )


def notify_vendor_order(order: Order) -> None:
    vendor = order.vendor
    phone = vendor.whatsapp_number or vendor.phone
    message = _build_order_message(order)

    wa_log = NotificationLog.objects.create(
        recipient=vendor.owner,
        recipient_phone=phone,
        channel=NotificationChannel.WHATSAPP,
        event_type="order.created",
        message=message,
        order=order,
        payload={"order_number": order.order_number},
    )

    whatsapp = WhatsAppService()
    success = whatsapp.send_text(phone, message, wa_log)

    if not success:
        sms_log = NotificationLog.objects.create(
            recipient=vendor.owner,
            recipient_phone=phone,
            channel=NotificationChannel.SMS,
            event_type="order.created.fallback",
            message=message,
            order=order,
        )
        SMSService().send(phone, message, sms_log)

    # Admin monitoring log
    NotificationLog.objects.create(
        channel=NotificationChannel.DASHBOARD,
        event_type="order.created.admin",
        message=f"New order {order.order_number} for {vendor.name}",
        order=order,
        status=NotificationStatus.SENT,
        sent_at=timezone.now(),
    )
