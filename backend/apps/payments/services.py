import hashlib
import hmac
import json
import uuid

import httpx
from django.conf import settings
from django.utils import timezone

from apps.orders.models import Order, OrderStatus, PaymentStatus
from apps.orders.services import transition_order
from apps.payments.models import PaymentTransaction


class PaymentError(Exception):
    pass


def _paystack_secret() -> str:
    key = getattr(settings, "PAYSTACK_SECRET_KEY", "") or ""
    if not key:
        raise PaymentError("Paystack is not configured.")
    return key


def _flutterwave_secret() -> str:
    key = getattr(settings, "FLUTTERWAVE_SECRET_KEY", "") or ""
    if not key:
        raise PaymentError("Flutterwave is not configured.")
    return key


def initialize_paystack(order: Order, email: str) -> dict:
    reference = f"DXR-PS-{order.order_number}-{uuid.uuid4().hex[:6]}"
    PaymentTransaction.objects.create(
        order=order,
        provider=PaymentTransaction.Provider.PAYSTACK,
        amount=order.total_amount,
        reference=reference,
    )

    response = httpx.post(
        "https://api.paystack.co/transaction/initialize",
        headers={
            "Authorization": f"Bearer {_paystack_secret()}",
            "Content-Type": "application/json",
        },
        json={
            "email": email or "customer@dexirush.com",
            "amount": order.total_amount * 100,
            "reference": reference,
            "metadata": {"order_id": str(order.id), "order_number": order.order_number},
            "callback_url": f"{settings.CUSTOMER_WEB_URL}/orders?payment=success",
        },
        timeout=30,
    )
    data = response.json()
    if not response.is_success or not data.get("status"):
        raise PaymentError(data.get("message", "Paystack initialization failed"))
    return {
        "provider": "paystack",
        "authorization_url": data["data"]["authorization_url"],
        "access_code": data["data"]["access_code"],
        "reference": reference,
    }


def initialize_flutterwave(order: Order, email: str) -> dict:
    reference = f"DXR-FW-{order.order_number}-{uuid.uuid4().hex[:6]}"
    PaymentTransaction.objects.create(
        order=order,
        provider=PaymentTransaction.Provider.FLUTTERWAVE,
        amount=order.total_amount,
        reference=reference,
    )

    response = httpx.post(
        "https://api.flutterwave.com/v3/payments",
        headers={
            "Authorization": f"Bearer {_flutterwave_secret()}",
            "Content-Type": "application/json",
        },
        json={
            "tx_ref": reference,
            "amount": order.total_amount,
            "currency": "NGN",
            "redirect_url": f"{settings.CUSTOMER_WEB_URL}/orders?payment=success",
            "customer": {"email": email or "customer@dexirush.com"},
            "meta": {"order_id": str(order.id)},
        },
        timeout=30,
    )
    data = response.json()
    if data.get("status") != "success":
        raise PaymentError(data.get("message", "Flutterwave initialization failed"))
    return {
        "provider": "flutterwave",
        "authorization_url": data["data"]["link"],
        "reference": reference,
    }


def mark_transaction_success(reference: str, provider_ref: str = "") -> Order | None:
    txn = PaymentTransaction.objects.filter(reference=reference).select_related("order").first()
    if not txn or txn.status == PaymentTransaction.Status.SUCCESS:
        return txn.order if txn else None

    txn.status = PaymentTransaction.Status.SUCCESS
    txn.provider_reference = provider_ref
    txn.completed_at = timezone.now()
    txn.save(update_fields=["status", "provider_reference", "completed_at"])

    order = txn.order
    order.payment_status = PaymentStatus.PAID
    order.save(update_fields=["payment_status", "updated_at"])
    return order


def verify_paystack_signature(payload: bytes, signature: str) -> bool:
    if not signature:
        return False
    digest = hmac.new(_paystack_secret().encode(), payload, hashlib.sha512).hexdigest()
    return hmac.compare_digest(digest, signature)


def verify_flutterwave_signature(payload: bytes, signature: str) -> bool:
    if not signature:
        return False
    digest = hmac.new(_flutterwave_secret().encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(digest, signature)


def handle_paystack_webhook(event: dict) -> None:
    if event.get("event") != "charge.success":
        return
    data = event.get("data", {})
    reference = data.get("reference")
    if reference:
        mark_transaction_success(reference, str(data.get("id", "")))


def handle_flutterwave_webhook(payload: dict) -> None:
    if payload.get("event") != "charge.completed":
        return
    data = payload.get("data", {})
    if data.get("status") != "successful":
        return
    reference = data.get("tx_ref")
    if reference:
        mark_transaction_success(reference, str(data.get("id", "")))


def refund_order(order: Order, reason: str, initiated_by) -> PaymentTransaction:
    if order.payment_status not in (PaymentStatus.PAID, PaymentStatus.PENDING):
        raise PaymentError("Order is not eligible for refund.")

    last_txn = (
        order.payment_transactions.filter(status=PaymentTransaction.Status.SUCCESS)
        .order_by("-created_at")
        .first()
    )

    refund_ref = f"REF-{order.order_number}-{uuid.uuid4().hex[:6]}"
    refund_txn = PaymentTransaction.objects.create(
        order=order,
        provider=last_txn.provider if last_txn else PaymentTransaction.Provider.COD,
        amount=order.total_amount,
        reference=refund_ref,
        status=PaymentTransaction.Status.REFUNDED,
        metadata={"reason": reason, "original_reference": last_txn.reference if last_txn else ""},
        completed_at=timezone.now(),
    )

    if last_txn and last_txn.provider == PaymentTransaction.Provider.PAYSTACK:
        try:
            httpx.post(
                f"https://api.paystack.co/refund",
                headers={"Authorization": f"Bearer {_paystack_secret()}"},
                json={"transaction": last_txn.provider_reference or last_txn.reference},
                timeout=30,
            )
        except Exception:
            pass  # Logged in admin; manual follow-up in Warri ops

    order.payment_status = PaymentStatus.REFUNDED
    order.save(update_fields=["payment_status", "updated_at"])
    if order.status not in (OrderStatus.CANCELLED, OrderStatus.DELIVERED):
        transition_order(order, OrderStatus.CANCELLED, initiated_by, notes=f"Refund: {reason}")

    return refund_txn
