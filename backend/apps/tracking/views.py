from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsAdminUser, IsCustomer
from apps.orders.models import Order, OrderStatus
from apps.riders.models import RiderProfile, RiderStatus
from apps.tracking.models import DeliveryTracking
from apps.tracking.serializers import DeliveryTrackingSerializer


class OrderTrackingView(generics.ListAPIView):
    serializer_class = DeliveryTrackingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        order_id = self.kwargs["order_id"]
        user = self.request.user
        order = Order.objects.filter(id=order_id).first()
        if not order:
            return DeliveryTracking.objects.none()
        if user.role == "customer" and order.customer_id != user.id:
            return DeliveryTracking.objects.none()
        return DeliveryTracking.objects.filter(order_id=order_id).order_by("-recorded_at")[:50]


class LiveRidersMapView(APIView):
    """Owner dashboard — online riders + active deliveries."""

    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        riders = RiderProfile.objects.filter(
            status=RiderStatus.APPROVED,
            is_online=True,
            current_latitude__isnull=False,
        ).select_related("user")

        active_orders = Order.objects.filter(
            status__in=[
                OrderStatus.PICKED_UP,
                OrderStatus.ON_THE_WAY,
                OrderStatus.READY_FOR_PICKUP,
            ],
            rider__isnull=False,
        ).select_related("rider", "vendor", "customer")

        return Response(
            {
                "riders": [
                    {
                        "user_id": str(r.user_id),
                        "phone": r.user.phone,
                        "latitude": float(r.current_latitude),
                        "longitude": float(r.current_longitude),
                    }
                    for r in riders
                ],
                "active_deliveries": [
                    {
                        "order_id": str(o.id),
                        "order_number": o.order_number,
                        "status": o.status,
                        "vendor_name": o.vendor.name,
                        "rider_id": str(o.rider_id) if o.rider_id else None,
                    }
                    for o in active_orders
                ],
            }
        )
