
from datetime import timedelta

from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from orders.models import Order


class SupportAskView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        question = str(
            request.data.get("question", "")
        ).strip().lower()

        order_id = request.data.get("order_id")

        if not question:
            return Response(
                {"detail": "question is required"},
                status=400
            )

        if not order_id:
            return Response({
                "answer": "Please provide your order ID.",
                "grounded": True
            })

        order = Order.objects.select_related(
            "rider", "restaurant"
        ).filter(
            id=order_id,
            customer=request.user
        ).first()

        if not order:
            return Response({
                "answer": (
                    "I cannot find an order matching that ID "
                    "in your account."
                ),
                "grounded": True
            }, status=404)

        now = timezone.now()
        age = now - order.created_at

        # Delay classification based on elapsed time
        if order.status in {"DELIVERED", "CANCELLED"}:
            delay = "NOT_APPLICABLE"
        elif age > timedelta(minutes=60):
            delay = "POTENTIAL_DELAY"
        elif age > timedelta(minutes=30):
            delay = "MODERATE_WAIT"
        else:
            delay = "NORMAL"

        if order.status == "CREATED":
            answer = "Your order has been created and is awaiting payment or processing."

        elif order.status == "PAYMENT_PENDING":
            answer = "Your order is waiting for payment confirmation."

        elif order.status == "READY":
            answer = "Your order is ready and waiting for rider dispatch."

        elif order.status == "DISPATCHING":
            answer = "Your order is currently being assigned to a rider."

        elif order.status == "ASSIGNED":
            answer = "A rider has been assigned to your order."

        elif order.status == "PICKED_UP":
            answer = "Your order has been picked up by the rider."

        elif order.status == "DELIVERED":
            answer = "Your order is marked as delivered."

        elif order.status == "CANCELLED":
            answer = "Your order has been cancelled."

        else:
            answer = f"Your order status is {order.status}."

        if "payment" in question:
            answer += (
                " Payment status: "
                + (
                    "confirmed."
                    if order.payment_cleared
                    else "not confirmed."
                )
            )

        elif any(word in question for word in [
            "rider", "delivery", "where", "track", "location"
        ]):
            if order.rider:
                rider = order.rider
                answer += (
                    f" Assigned rider ID: {rider.id}."
                )

                if (
                    rider.latitude is not None
                    and rider.longitude is not None
                ):
                    answer += (
                        " Latest rider location is available."
                    )
            else:
                answer += " No rider has been assigned yet."

        return Response({
            "answer": answer,
            "grounded": True,
            "order_id": str(order.id),
            "status": order.status,
            "payment_cleared": order.payment_cleared,
            "delay_classification": delay,
            "created_at": order.created_at,
            "updated_at": order.updated_at
        })
