import hashlib, hmac, json
from django.conf import settings
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from orders.models import Order
from .models import PaymentEvent

class PaymentWebhookView(APIView):
    authentication_classes=[]
    permission_classes=[AllowAny]
    def post(self,request):
        raw=request.body
        supplied=request.headers.get("X-Webhook-Signature","")
        expected=hmac.new(settings.PAYMENT_WEBHOOK_SECRET.encode(),raw,hashlib.sha256).hexdigest()
        if not hmac.compare_digest(supplied,expected):
            return Response({"detail":"Invalid webhook signature"},status=401)
        try: data=json.loads(raw.decode("utf-8"))
        except Exception: return Response({"detail":"Invalid JSON"},status=400)
        event_id=str(data.get("event_id",""))
        order_id=str(data.get("order_id",""))
        event_type=data.get("type")
        if not event_id or not order_id or event_type not in {"payment.succeeded","payment.failed"}:
            return Response({"detail":"event_id, order_id and supported type are required"},status=400)
        with transaction.atomic():
            event,created=PaymentEvent.objects.get_or_create(event_id=event_id,defaults={"order_id":order_id,"event_type":event_type,"payload":data})
            if not created: return Response({"received":True,"duplicate":True})
            order=Order.objects.select_for_update().filter(id=order_id).first()
            if not order: return Response({"detail":"Order not found"},status=404)
            if event_type=="payment.succeeded":
                order.payment_cleared=True
                if order.status=="CREATED": order.status="READY"
            else:
                order.payment_cleared=False
                if order.status in {"CREATED","PAYMENT_PENDING"}: order.status="PAYMENT_PENDING"
            order.save(update_fields=["payment_cleared","status","updated_at"])
        return Response({"received":True,"duplicate":False})
