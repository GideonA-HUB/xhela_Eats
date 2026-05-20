"""Order business logic — financial calculations and status transitions."""
import random
import string
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Address
from apps.menus.models import MenuItem
from apps.orders.models import Order, OrderItem, OrderStatus, OrderStatusLog, PaymentStatus
from apps.vendors.models import Vendor, VendorStatus


class OrderServiceError(Exception):
    pass


def generate_order_number() -> str:
    suffix = "".join(random.choices(string.digits, k=6))
    return f"DXR{suffix}"


def calculate_financials(
    subtotal: int,
    commission_rate: Decimal,
    delivery_fee: int | None = None,
    promo_discount: int = 0,
    rider_payout: int | None = None,
) -> dict:
    """
    Example: subtotal ₦5000, 15% commission, delivery ₦800
    commission: ₦750, vendor: ₦4250, rider: ₦550, platform: ₦1000
    """
    delivery_fee = delivery_fee if delivery_fee is not None else settings.DEFAULT_DELIVERY_FEE
    rider_payout = rider_payout if rider_payout is not None else 550

    commission_amount = int(subtotal * float(commission_rate))
    vendor_payout = subtotal - commission_amount
    platform_fee = commission_amount + delivery_fee - rider_payout
    total_amount = subtotal + delivery_fee - promo_discount

    return {
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "commission_rate": commission_rate,
        "commission_amount": commission_amount,
        "vendor_payout": vendor_payout,
        "rider_payout": rider_payout,
        "platform_fee": platform_fee,
        "total_amount": max(total_amount, 0),
        "promo_discount": promo_discount,
    }


VALID_TRANSITIONS: dict[str, set[str]] = {
    OrderStatus.PENDING: {OrderStatus.ACCEPTED, OrderStatus.CANCELLED},
    OrderStatus.ACCEPTED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY_FOR_PICKUP, OrderStatus.CANCELLED},
    OrderStatus.READY_FOR_PICKUP: {OrderStatus.PICKED_UP, OrderStatus.CANCELLED},
    OrderStatus.PICKED_UP: {OrderStatus.ON_THE_WAY},
    OrderStatus.ON_THE_WAY: {OrderStatus.DELIVERED, OrderStatus.FAILED_DELIVERY},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
    OrderStatus.FAILED_DELIVERY: set(),
}


@transaction.atomic
def create_order(
    customer,
    vendor_id,
    address_id,
    items: list[dict],
    payment_method: str = "cod",
    customer_notes: str = "",
    promo_code: str = "",
    promo_discount: int = 0,
) -> Order:
    vendor = Vendor.objects.select_for_update().get(id=vendor_id)
    if vendor.status != VendorStatus.APPROVED:
        raise OrderServiceError("Vendor is not available.")
    if not vendor.is_open:
        raise OrderServiceError("Vendor is currently closed.")

    address = Address.objects.get(id=address_id, user=customer)

    order_items_data = []
    subtotal = 0
    for item in items:
        menu_item = MenuItem.objects.get(id=item["menu_item_id"], vendor=vendor)
        if not menu_item.is_available:
            raise OrderServiceError(f"{menu_item.name} is unavailable.")
        qty = item.get("quantity", 1)
        line_total = menu_item.price * qty
        subtotal += line_total
        order_items_data.append(
            {
                "menu_item": menu_item,
                "quantity": qty,
                "line_total": line_total,
                "special_instructions": item.get("special_instructions", ""),
            }
        )

    if subtotal < vendor.min_order_amount:
        raise OrderServiceError(
            f"Minimum order is ₦{vendor.min_order_amount:,}."
        )

    financials = calculate_financials(
        subtotal=subtotal,
        commission_rate=vendor.commission_rate,
        promo_discount=promo_discount,
    )

    order_number = generate_order_number()
    while Order.objects.filter(order_number=order_number).exists():
        order_number = generate_order_number()

    order = Order.objects.create(
        order_number=order_number,
        customer=customer,
        vendor=vendor,
        delivery_address=address,
        payment_method=payment_method,
        payment_status=PaymentStatus.PENDING if payment_method == "cod" else PaymentStatus.PENDING,
        customer_notes=customer_notes,
        promo_code=promo_code,
        **financials,
    )

    for data in order_items_data:
        mi = data["menu_item"]
        OrderItem.objects.create(
            order=order,
            menu_item_id=mi.id,
            name=mi.name,
            unit_price=mi.price,
            quantity=data["quantity"],
            line_total=data["line_total"],
            special_instructions=data["special_instructions"],
        )

    log_status_change(order, "", OrderStatus.PENDING, customer)
    return order


def log_status_change(order, from_status, to_status, user, notes=""):
    OrderStatusLog.objects.create(
        order=order,
        from_status=from_status or "",
        to_status=to_status,
        changed_by=user,
        notes=notes,
    )


@transaction.atomic
def transition_order(order: Order, new_status: str, user, notes: str = "") -> Order:
    allowed = VALID_TRANSITIONS.get(order.status, set())
    if new_status not in allowed:
        raise OrderServiceError(
            f"Cannot transition from {order.status} to {new_status}."
        )
    old_status = order.status
    order.status = new_status
    update_fields = ["status", "updated_at"]

    if new_status == OrderStatus.ACCEPTED:
        order.vendor_responded_at = timezone.now()
        update_fields.append("vendor_responded_at")
    if new_status == OrderStatus.DELIVERED:
        order.delivered_at = timezone.now()
        order.payment_status = PaymentStatus.PAID
        update_fields.extend(["delivered_at", "payment_status"])

    order.save(update_fields=update_fields)
    log_status_change(order, old_status, new_status, user, notes)
    return order


@transaction.atomic
def assign_rider(order: Order, rider, assigned_by) -> Order:
    if order.status not in (
        OrderStatus.READY_FOR_PICKUP,
        OrderStatus.ACCEPTED,
        OrderStatus.PREPARING,
    ):
        raise OrderServiceError("Order not ready for rider assignment.")
    order.rider = rider
    order.assigned_at = timezone.now()
    order.save(update_fields=["rider", "assigned_at", "updated_at"])
    log_status_change(order, order.status, order.status, assigned_by, "Rider assigned")
    return order
