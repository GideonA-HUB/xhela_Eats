from apps.tracking.models import DeliveryTracking


def record_location(rider, coords: dict, order=None):
    DeliveryTracking.objects.create(
        rider=rider,
        order=order,
        latitude=coords["latitude"],
        longitude=coords["longitude"],
    )
