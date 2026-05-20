from django.urls import re_path

from apps.orders.consumers_ws import OrderConsumer

websocket_urlpatterns = [
    re_path(r"ws/orders/$", OrderConsumer.as_asgi()),
]
