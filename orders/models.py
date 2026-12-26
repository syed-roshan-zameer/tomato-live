import uuid
from django.conf import settings
from django.db import models
from restaurants.models import Restaurant


class Order(models.Model):
    STATUSES = [
        (x, x.title())
        for x in [
            "CREATED",
            "PAYMENT_PENDING",
            "READY",
            "DISPATCHING",
            "ASSIGNED",
            "PICKED_UP",
            "DELIVERED",
            "CANCELLED",
        ]
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="customer_orders"
    )

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.PROTECT,
        related_name="orders",
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=24,
        choices=STATUSES,
        default="CREATED"
    )

    total = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_address = models.CharField(max_length=255)
    delivery_latitude = models.FloatField(null=True, blank=True)
    delivery_longitude = models.FloatField(null=True, blank=True)

    rider = models.ForeignKey(
        "riders.RiderProfile",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders"
    )

    payment_cleared = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class IdempotencyRecord(models.Model):
    key = models.CharField(max_length=255)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    response_order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "key"],
                name="unique_idempotency_key_per_user"
            )
        ]