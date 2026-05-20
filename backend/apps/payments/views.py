import json

from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.models import SiteSettings
from apps.core.permissions import IsAdminUser, IsCustomer
from apps.orders.models import Order
from apps.payments.services import (
    PaymentError,
    handle_flutterwave_webhook,
    handle_paystack_webhook,
    initialize_flutterwave,
    initialize_paystack,
    refund_order,
    verify_flutterwave_signature,
    verify_paystack_signature,
)


class InitializePaymentView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def post(self, request):
        settings = SiteSettings.load()
        if not settings.enable_online_payments:
            return Response(
                {"detail": "Online payments are not enabled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order_id = request.data.get("order_id")
        provider = request.data.get("provider", "paystack")
        order = Order.objects.filter(id=order_id, customer=request.user).first()
        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            if provider == "flutterwave":
                result = initialize_flutterwave(order, request.user.email or "")
            else:
                result = initialize_paystack(order, request.user.email or "")
        except PaymentError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(result)


class RefundOrderView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, order_id):
        order = Order.objects.filter(id=order_id).first()
        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        reason = request.data.get("reason", "Admin refund")
        try:
            txn = refund_order(order, reason, request.user)
        except PaymentError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"message": "Refund processed.", "reference": txn.reference})


@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def paystack_webhook(request):
    signature = request.headers.get("x-paystack-signature", "")
    try:
        if not verify_paystack_signature(request.body, signature):
            return Response({"detail": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)
        handle_paystack_webhook(json.loads(request.body))
    except PaymentError:
        return Response({"detail": "Payments not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    except json.JSONDecodeError:
        return Response({"detail": "Invalid JSON"}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"status": "ok"})


@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def flutterwave_webhook(request):
    signature = request.headers.get("verif-hash", "")
    try:
        if not verify_flutterwave_signature(request.body, signature):
            return Response({"detail": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)
        handle_flutterwave_webhook(json.loads(request.body))
    except PaymentError:
        return Response({"detail": "Payments not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    except json.JSONDecodeError:
        return Response({"detail": "Invalid JSON"}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"status": "ok"})


# Legacy alias
InitializePaystackView = InitializePaymentView
