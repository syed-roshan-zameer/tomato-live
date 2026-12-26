
from django.db import transaction
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import RiderOffer
from .services import create_nearest_offer
from orders.models import Order
from riders.models import RiderProfile


class RiderOffersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, rider_id):
        if request.user.role != "RIDER" and not request.user.is_staff:
            return Response({"detail": "Rider role required"}, status=403)

        if request.user.role == "RIDER":
            profile = RiderProfile.objects.filter(user=request.user).first()
            if not profile or profile.id != rider_id:
                return Response({"detail": "Forbidden"}, status=403)
        else:
            profile = RiderProfile.objects.filter(id=rider_id).first()

        if not profile:
            return Response({"detail": "Rider not found"}, status=404)

        now = timezone.now()

        RiderOffer.objects.filter(
            rider=profile,
            status="PENDING",
            expires_at__lte=now,
        ).update(status="EXPIRED")

        offers = RiderOffer.objects.filter(
            rider=profile,
            status="PENDING",
            expires_at__gt=now,
        ).select_related("order")

        return Response([
            {
                "id": str(offer.id),
                "order_id": str(offer.order_id),
                "expires_at": offer.expires_at,
                "total": str(offer.order.total),
            }
            for offer in offers
        ])


class AcceptOfferView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, rider_id, offer_id):
        if request.user.role != "RIDER" and not request.user.is_staff:
            return Response({"detail": "Rider role required"}, status=403)

        offer = RiderOffer.objects.select_for_update().filter(
            id=offer_id,
            rider__id=rider_id,
        ).first()

        if not offer:
            return Response({"detail": "Offer not found"}, status=404)

        if request.user.role == "RIDER":
            if offer.rider.user_id != request.user.id:
                return Response({"detail": "Forbidden"}, status=403)

        order = Order.objects.select_for_update().get(id=offer.order_id)
        rider = RiderProfile.objects.select_for_update().get(id=offer.rider_id)

        if offer.status != "PENDING" or offer.expires_at <= timezone.now():
            return Response({"detail": "Offer expired or already handled"}, status=409)

        if not order.payment_cleared:
            return Response({"detail": "Payment not cleared"}, status=409)

        if order.rider_id:
            return Response({"detail": "Order already assigned"}, status=409)

        if rider.active_orders >= rider.capacity:
            return Response({"detail": "Rider capacity reached"}, status=409)

        rider.active_orders += 1
        rider.save(update_fields=["active_orders"])

        order.rider = rider
        order.status = "ASSIGNED"
        order.save(update_fields=["rider", "status", "updated_at"])

        offer.status = "ACCEPTED"
        offer.save(update_fields=["status"])

        RiderOffer.objects.filter(
            order=order,
            status="PENDING",
        ).exclude(id=offer.id).update(status="CLOSED")

        return Response({
            "order_id": str(order.id),
            "status": order.status,
            "rider_id": rider.id,
        })


class DispatchOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        if not request.user.is_staff:
            return Response({"detail": "Admin only"}, status=403)

        try:
            offer = create_nearest_offer(order_id)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found"}, status=404)

        if not offer:
            return Response(
                {"detail": "No eligible rider or order not dispatchable"},
                status=409,
            )

        return Response({
            "offer_id": str(offer.id),
            "rider_id": offer.rider_id,
            "expires_at": offer.expires_at,
        }, status=201)
