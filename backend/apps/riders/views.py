from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsAdminUser, IsRider
from apps.orders.models import Order
from apps.orders.serializers import OrderSerializer, OrderStatusUpdateSerializer
from apps.orders.services import OrderServiceError, transition_order
from apps.orders.models import OrderStatus
from apps.riders.models import PayoutRequest, RiderProfile
from apps.riders.serializers import (
    PayoutRequestSerializer,
    RiderLocationSerializer,
    RiderProfileSerializer,
)


class RiderProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = RiderProfileSerializer
    permission_classes = [IsAuthenticated, IsRider]

    def get_object(self):
        return self.request.user.rider_profile


class RiderOnlineStatusView(APIView):
    permission_classes = [IsAuthenticated, IsRider]

    def patch(self, request):
        profile = request.user.rider_profile
        is_online = request.data.get("is_online")
        if is_online is None:
            return Response({"detail": "is_online required."}, status=status.HTTP_400_BAD_REQUEST)
        profile.is_online = bool(is_online)
        profile.save(update_fields=["is_online", "updated_at"])
        return Response(RiderProfileSerializer(profile).data)


class RiderLocationView(APIView):
    permission_classes = [IsAuthenticated, IsRider]

    def post(self, request):
        serializer = RiderLocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = request.user.rider_profile
        profile.current_latitude = serializer.validated_data["latitude"]
        profile.current_longitude = serializer.validated_data["longitude"]
        profile.save(update_fields=["current_latitude", "current_longitude", "updated_at"])
        from apps.tracking.services import record_location

        record_location(request.user, serializer.validated_data)
        return Response({"message": "Location updated."})


class RiderOrdersView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsRider]

    def get_queryset(self):
        return Order.objects.filter(rider=self.request.user).prefetch_related("items")


class RiderAcceptOrderView(APIView):
    permission_classes = [IsAuthenticated, IsRider]

    def post(self, request, pk):
        order = Order.objects.filter(id=pk, rider=request.user).first()
        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        try:
            transition_order(order, OrderStatus.PICKED_UP, request.user)
        except OrderServiceError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data)


class RiderOrderStatusView(APIView):
    """Rider updates delivery status (on_the_way, delivered, etc.)."""

    permission_classes = [IsAuthenticated, IsRider]

    def patch(self, request, pk):
        order = Order.objects.filter(id=pk, rider=request.user).first()
        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            transition_order(
                order,
                serializer.validated_data["status"],
                request.user,
                serializer.validated_data.get("notes", ""),
            )
        except OrderServiceError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data)


class RiderPayoutListCreateView(generics.ListCreateAPIView):
    serializer_class = PayoutRequestSerializer
    permission_classes = [IsAuthenticated, IsRider]

    def get_queryset(self):
        return PayoutRequest.objects.filter(rider=self.request.user.rider_profile)

    def perform_create(self, serializer):
        serializer.save(rider=self.request.user.rider_profile)


class AdminRiderListView(generics.ListAPIView):
    queryset = RiderProfile.objects.select_related("user").all()
    serializer_class = RiderProfileSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
