from django.conf import settings
from django.db import models
from django.utils import timezone
from datetime import timedelta
class RiderProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="rider_profile")
    is_available = models.BooleanField(default=True)
    capacity = models.PositiveIntegerField(default=1)
    active_orders = models.PositiveIntegerField(default=0)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    last_location_at = models.DateTimeField(null=True, blank=True)
    @property
    def is_online(self):
        return bool(self.last_location_at and timezone.now() - self.last_location_at <= timedelta(seconds=60))
