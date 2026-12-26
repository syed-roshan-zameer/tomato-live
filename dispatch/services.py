
import math
from datetime import timedelta

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from riders.models import RiderProfile
from orders.models import Order
from .models import RiderOffer


def distance_km(a_lat, a_lon, b_lat, b_lon):
    radius = 6371

    p1 = math.radians(a_lat)
    p2 = math.radians(b_lat)
    dp = math.radians(b_lat - a_lat)
    dl = math.radians(b_lon - a_lon)

    x = (
        math.sin(dp / 2) ** 2
        + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(x))


@transaction.atomic
def create_nearest_offer(order_id):
    order = Order.objects.select_for_update().get(id=order_id)

    if not order.payment_cleared:
        return None

    if order.status not in {"READY", "DISPATCHING"}:
        return None

    if order.delivery_latitude is None or order.delivery_longitude is None:
        return None

    now = timezone.now()

    RiderOffer.objects.filter(
        order=order,
        status="PENDING",
        expires_at__lte=now,
    ).update(status="EXPIRED")

    existing = RiderOffer.objects.filter(
        order=order,
        status="PENDING",
        expires_at__gt=now,
    ).first()

    if existing:
        return existing

    riders = RiderProfile.objects.select_for_update().filter(
        is_available=True,
        active_orders__lt=F("capacity"),
    ).select_related("user")

    candidates = []

    for rider in riders:
        if not rider.is_online:
            continue

        if rider.latitude is None or rider.longitude is None:
            continue

        candidates.append((
            distance_km(
                order.delivery_latitude,
                order.delivery_longitude,
                rider.latitude,
                rider.longitude,
            ),
            rider,
        ))

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0])

    rider = candidates[0][1]

    offer = RiderOffer.objects.create(
        order=order,
        rider=rider,
        expires_at=now + timedelta(seconds=30),
    )

    order.status = "DISPATCHING"
    order.save(update_fields=["status", "updated_at"])

    return offer
