
from django.db import transaction, IntegrityError
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order, IdempotencyRecord
from .serializers import OrderCreateSerializer, OrderSerializer
from restaurants.models import Restaurant
from riders.models import RiderProfile


class OrderListCreateView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Order.objects.select_related(
            "customer", "restaurant", "rider"
        )
        if self.request.user.is_staff:
            return qs
        return qs.filter(customer=self.request.user)

    def create(self, request, *args, **kwargs):
        key = request.headers.get("Idempotency-Key")

        if not key:
            return Response(
                {"detail": "Idempotency-Key header is required"},
                status=400
            )

        existing = IdempotencyRecord.objects.filter(
            key=key,
            user=request.user
        ).select_related("response_order").first()

        if existing:
            return Response(
                OrderSerializer(existing.response_order).data,
                status=200
            )

        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            with transaction.atomic():
                order = serializer.save(customer=request.user)

                IdempotencyRecord.objects.create(
                    key=key,
                    user=request.user,
                    response_order=order
                )

        except IntegrityError:
            existing = IdempotencyRecord.objects.filter(
                key=key,
                user=request.user
            ).select_related("response_order").first()

            if existing:
                return Response(
                    OrderSerializer(existing.response_order).data,
                    status=200
                )
            raise

        return Response(OrderSerializer(order).data, status=201)



class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    lookup_field = "id"
    lookup_url_kwarg = "order_id"
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Order.objects.select_related(
            "customer", "restaurant", "rider"
        )
        if self.request.user.is_staff:
            return qs
        return qs.filter(customer=self.request.user)        


class OrderStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    TRANSITIONS = {
        "CREATED": {"PAYMENT_PENDING", "CANCELLED"},
        "PAYMENT_PENDING": {"READY", "CANCELLED"},
        "READY": {"DISPATCHING", "CANCELLED"},
        "DISPATCHING": {"ASSIGNED", "READY", "CANCELLED"},
        "ASSIGNED": {"PICKED_UP", "CANCELLED"},
        "PICKED_UP": {"DELIVERED"},
        "DELIVERED": set(),
        "CANCELLED": set(),
    }

    @transaction.atomic
    def post(self, request, order_id):
        order = Order.objects.select_for_update().filter(
            id=order_id
        ).first()

        if not order:
            return Response(
                {"detail": "Order not found"},
                status=404
            )

        new_status = request.data.get("status")

        # Customer permissions
        if request.user.role == "CUSTOMER":
            if order.customer_id != request.user.id:
                return Response(
                    {"detail": "Forbidden"},
                    status=403
                )

            if new_status != "CANCELLED":
                return Response(
                    {"detail": "Customers can only cancel orders"},
                    status=403
                )

        # Rider permissions
        elif request.user.role == "RIDER":
            rider = RiderProfile.objects.filter(
                user=request.user
            ).first()

            if not rider or order.rider_id != rider.id:
                return Response(
                    {"detail": "This order is not assigned to you"},
                    status=403
                )

            if new_status not in {"PICKED_UP", "DELIVERED"}:
                return Response(
                    {"detail": "Riders can only update pickup or delivery status"},
                    status=403
                )

        # Restaurant permissions
        elif request.user.role == "RESTAURANT":
            owns_restaurant = Restaurant.objects.filter(
                id=order.restaurant_id,
                owner=request.user
            ).exists()

            if not owns_restaurant:
                return Response(
                    {"detail": "Forbidden"},
                    status=403
                )

            if new_status != "READY":
                return Response(
                    {"detail": "Restaurants can only mark orders READY"},
                    status=403
                )

        # Admin permissions
        elif not request.user.is_staff:
            return Response(
                {"detail": "Forbidden"},
                status=403
            )

        if new_status not in self.TRANSITIONS.get(order.status, set()):
            return Response(
                {
                    "detail": (
                        f"Illegal transition: "
                        f"{order.status} -> {new_status}"
                    )
                },
                status=409
            )

        if (
            new_status in {"READY", "DISPATCHING"}
            and not order.payment_cleared
        ):
            return Response(
                {"detail": "Payment must be cleared first"},
                status=409
            )

        order.status = new_status
        order.save(update_fields=["status", "updated_at"])

        return Response(OrderSerializer(order).data)
