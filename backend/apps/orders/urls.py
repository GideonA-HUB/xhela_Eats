from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.orders.views import (
    AdminOrderViewSet,
    CreateOrderView,
    CreateReviewView,
    CustomerOrderDetailView,
    CustomerOrderListView,
    VendorOrderViewSet,
)

router = DefaultRouter()
router.register(r"vendor/orders", VendorOrderViewSet, basename="vendor-order")
router.register(r"admin/orders", AdminOrderViewSet, basename="admin-order")

urlpatterns = [
    path("orders/", CreateOrderView.as_view(), name="order-create"),
    path("orders/history/", CustomerOrderListView.as_view(), name="order-history"),
    path("orders/<uuid:pk>/", CustomerOrderDetailView.as_view(), name="order-detail"),
    path("reviews/", CreateReviewView.as_view(), name="review-create"),
    path("", include(router.urls)),
]
