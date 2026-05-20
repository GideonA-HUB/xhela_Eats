from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def broadcast_order_update(order):
    """Push order updates to vendor, customer, and admin channels."""
    channel_layer = get_channel_layer()
    if not channel_layer:
        return

    payload = {
        "type": "order.update",
        "order_id": str(order.id),
        "order_number": order.order_number,
        "status": order.status,
        "vendor_id": str(order.vendor_id),
        "customer_id": str(order.customer_id),
    }

    groups = [
        f"vendor_{order.vendor_id}",
        f"customer_{order.customer_id}",
        "admin_orders",
    ]
    if order.rider_id:
        groups.append(f"rider_{order.rider_id}")

    for group in groups:
        async_to_sync(channel_layer.group_send)(
            group,
            {"type": "order.message", "data": payload},
        )
