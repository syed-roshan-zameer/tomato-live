from django.db import models
class PaymentEvent(models.Model):
    event_id = models.CharField(max_length=160, unique=True)
    order_id = models.CharField(max_length=64)
    event_type = models.CharField(max_length=80)
    received_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField(default=dict)
