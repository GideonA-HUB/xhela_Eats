from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsAdminUser, IsCustomer, IsRider, IsVendorOrAdmin
from apps.orders.models import Order, OrderStatus, Review
from apps.orders.serializers import (
    AssignRiderSerializer,
    CreateOrderSerializer,
    OrderSerializer,
    OrderStatusUpdateSerializer,
    ReviewSerializer,
)
from apps.orders.services import OrderServiceError, assign_rider, create_order, transition_order

User = get_user_model()


class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            order = create_order(
                customer=request.user,
                vendor_id=data["vendor_id"],
                address_id=data["address_id"],
                items=data["items"],
                payment_method=data["payment_method"],
                customer_notes=data.get("customer_notes", ""),
                promo_code=data.get("promo_code", ""),
                promo_discount=data.get("promo_discount", 0),
            )
        except OrderServiceError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class CustomerOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomer]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status"]

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user).prefetch_related("items")


class CustomerOrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user).prefetch_related("items")


class VendorOrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsVendorOrAdmin]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status"]

    def get_queryset(self):
        user = self.request.user
        if user.role in ("owner_admin", "support_admin"):
            vendor_id = self.request.query_params.get("vendor_id")
            qs = Order.objects.all()
            if vendor_id:
                qs = qs.filter(vendor_id=vendor_id)
            return qs.prefetch_related("items")
        return Order.objects.filter(vendor=user.vendor_profile).prefetch_related("items")

    @action(detail=True, methods=["patch"])
    def status(self, request, pk=None):
        order = self.get_object()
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


class AdminOrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Order.objects.select_related("vendor", "customer", "rider").prefetch_related("items")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status", "vendor", "payment_status"]

    @action(detail=True, methods=["post"])
    def assign_rider(self, request, pk=None):
        order = self.get_object()
        serializer = AssignRiderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rider = User.objects.filter(id=serializer.validated_data["rider_id"], role="rider").first()
        if not rider:
            return Response({"detail": "Rider not found."}, status=status.HTTP_404_NOT_FOUND)
        try:
            assign_rider(order, rider, request.user)
        except OrderServiceError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data)


class CreateReviewView(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def perform_create(self, serializer):
        order = Order.objects.get(
            id=self.request.data["order"],
            customer=self.request.user,
            status=OrderStatus.DELIVERED,
        )
        review = serializer.save(customer=self.request.user, vendor=order.vendor)
        self._update_vendor_rating(order.vendor)

    def _update_vendor_rating(self, vendor):
        from django.db.models import Avg, Count

        agg = Review.objects.filter(vendor=vendor).aggregate(avg=Avg("rating"), count=Count("id"))
        vendor.average_rating = agg["avg"] or 0
        vendor.rating_count = agg["count"] or 0
        vendor.save(update_fields=["average_rating", "rating_count"])
