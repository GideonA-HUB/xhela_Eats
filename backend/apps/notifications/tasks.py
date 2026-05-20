from celery import shared_task
from django.utils import timezone

from apps.notifications.models import NotificationChannel, NotificationLog, NotificationStatus
from apps.notifications.services.order_notifications import notify_vendor_order as _notify
from apps.notifications.services.sms_service import SMSService
from apps.orders.models import Order, OrderStatus


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def notify_vendor_new_order(self, order_id: str):
    try:
        order = Order.objects.prefetch_related("items", "vendor").get(id=order_id)
    except Order.DoesNotExist:
        return
    _notify(order)


@shared_task
def check_vendor_sla_escalation():
    from datetime import timedelta

    from django.conf import settings

    cutoff = timezone.now() - timedelta(minutes=settings.VENDOR_RESPONSE_TIMEOUT_MINUTES)
    stale_orders = Order.objects.filter(
        status=OrderStatus.PENDING,
        vendor_responded_at__isnull=True,
        created_at__lte=cutoff,
    ).select_related("vendor")

    for order in stale_orders:
        NotificationLog.objects.create(
            channel=NotificationChannel.DASHBOARD,
            event_type="order.escalation",
            message=f"Vendor {order.vendor.name} has not responded to order {order.order_number}",
            order=order,
            status=NotificationStatus.SENT,
            sent_at=timezone.now(),
        )


@shared_task
def retry_failed_sms_notifications():
    """Phase 2: retry failed SMS logs (hardened fallback)."""
    failed = NotificationLog.objects.filter(
        channel=NotificationChannel.SMS,
        status=NotificationStatus.FAILED,
        retry_count__lt=3,
    ).order_by("created_at")[:50]

    sms = SMSService()
    for log in failed:
        sms.send(log.recipient_phone, log.message, log)


@shared_task
def send_push_notification(user_id: str, title: str, body: str, data: dict | None = None):
    """Queue push via registered device tokens (integrate Expo/FCM in production)."""
    from apps.accounts.models import User
    from apps.notifications.models import DeviceToken

    tokens = DeviceToken.objects.filter(user_id=user_id, is_active=True)
    for device in tokens:
        NotificationLog.objects.create(
            channel=NotificationChannel.PUSH,
            recipient_id=user_id,
            event_type="push.notification",
            subject=title,
            message=body,
            payload=data or {},
            status=NotificationStatus.SENT,
            sent_at=timezone.now(),
        )
    if not tokens.exists():
        try:
            user = User.objects.get(id=user_id)
            if user.phone:
                SMSService().send(user.phone, f"{title}: {body}")
        except User.DoesNotExist:
            pass
