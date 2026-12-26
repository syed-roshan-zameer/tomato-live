import json, time
from django.http import StreamingHttpResponse
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from orders.models import Order

class OrderTrackView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request,order_id):
        order=Order.objects.select_related("rider","rider__user").filter(id=order_id).first()
        if not order: return Response({"detail":"Order not found"},status=404)
        if not request.user.is_staff and order.customer_id!=request.user.id: return Response({"detail":"Forbidden"},status=403)
        rider=order.rider
        data={"order_id":str(order.id),"status":order.status,"eta_minutes":None,"rider_location":None,"updated_at":order.updated_at}
        if rider and rider.latitude is not None:
            data["rider_location"]={"latitude":rider.latitude,"longitude":rider.longitude,"last_location_at":rider.last_location_at}
            # Baseline ETA estimate; replace with a routing provider for production.
            data["eta_minutes"]=max(1,round(2))
        return Response(data)

def order_stream(request,order_id):
    def events():
        last=None
        for _ in range(30):
            order=Order.objects.filter(id=order_id).first()
            if order is None:
                yield "event: error\ndata: {\"detail\":\"Order not found\"}\n\n"; return
            payload={"order_id":str(order.id),"status":order.status,"updated_at":order.updated_at.isoformat()}
            encoded=json.dumps(payload)
            if encoded!=last:
                yield f"event: order_update\ndata: {encoded}\n\n"; last=encoded
            time.sleep(2)
    response=StreamingHttpResponse(events(),content_type="text/event-stream")
    response["Cache-Control"]="no-cache"
    response["X-Accel-Buffering"]="no"
    return response
