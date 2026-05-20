from django.urls import path

from apps.riders.views import (
    AdminRiderListView,
    RiderAcceptOrderView,
    RiderLocationView,
    RiderOnlineStatusView,
    RiderOrderStatusView,
    RiderOrdersView,
    RiderPayoutListCreateView,
    RiderProfileView,
)

urlpatterns = [
    path("rider/profile/", RiderProfileView.as_view(), name="rider-profile"),
    path("rider/status/", RiderOnlineStatusView.as_view(), name="rider-status"),
    path("rider/location/", RiderLocationView.as_view(), name="rider-location"),
    path("rider/orders/", RiderOrdersView.as_view(), name="rider-orders"),
    path("rider/orders/<uuid:pk>/accept/", RiderAcceptOrderView.as_view(), name="rider-accept"),
    path("rider/orders/<uuid:pk>/status/", RiderOrderStatusView.as_view(), name="rider-order-status"),
    path("rider/payouts/", RiderPayoutListCreateView.as_view(), name="rider-payouts"),
    path("admin/riders/", AdminRiderListView.as_view(), name="admin-riders"),
]
