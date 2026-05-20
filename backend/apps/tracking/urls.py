from django.urls import path

from apps.tracking.views import LiveRidersMapView, OrderTrackingView

urlpatterns = [
    path("orders/<uuid:order_id>/track/", OrderTrackingView.as_view(), name="order-tracking"),
    path("admin/tracking/live/", LiveRidersMapView.as_view(), name="live-riders-map"),
]
