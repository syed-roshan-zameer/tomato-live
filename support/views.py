from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from orders.models import Order

class SupportAskView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        question=str(request.data.get("question","")).strip()
        order_id=request.data.get("order_id")
        if not question: return Response({"detail":"question is required"},status=400)
        if not order_id: return Response({"answer":"Please provide your order ID so I can check the order-specific information.","grounded":True})
        order=Order.objects.filter(id=order_id,customer=request.user).first()
        if not order: return Response({"answer":"I cannot find an order matching that ID in your account. Please check the ID.","grounded":True},status=404)
        if order.status in {"CREATED","PAYMENT_PENDING"}: answer=f"Your order is currently {order.status.lower().replace('_',' ')}."
        elif order.status in {"READY","DISPATCHING"}: answer=f"Your order is {order.status.lower()}. It is awaiting rider assignment or dispatch."
        elif order.status=="ASSIGNED": answer="A rider has been assigned to your order."
        elif order.status=="PICKED_UP": answer="Your order has been picked up and is on its way."
        elif order.status=="DELIVERED": answer="The order is marked as delivered."
        else: answer=f"Your order status is {order.status.lower()}."
        return Response({"answer":answer,"grounded":True,"order_id":str(order.id),"status":order.status,"delay_classification":"UNKNOWN"})
