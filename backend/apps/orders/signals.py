from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.orders.models import Order, OrderStatus


@receiver(post_save, sender=Order)
def on_order_created_or_updated(sender, instance, created, **kwargs):
    from apps.notifications.tasks import notify_vendor_new_order
    from apps.orders.consumers import broadcast_order_update

    if created:
        notify_vendor_new_order.delay(str(instance.id))
    broadcast_order_update(instance)
