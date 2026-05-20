from django.urls import path

from apps.payments.views import (
    InitializePaymentView,
    RefundOrderView,
    flutterwave_webhook,
    paystack_webhook,
)

urlpatterns = [
    path("payments/initialize/", InitializePaymentView.as_view(), name="payment-init"),
    path("payments/paystack/webhook/", paystack_webhook, name="paystack-webhook"),
    path("payments/flutterwave/webhook/", flutterwave_webhook, name="flutterwave-webhook"),
    path("admin/orders/<uuid:order_id>/refund/", RefundOrderView.as_view(), name="order-refund"),
]
