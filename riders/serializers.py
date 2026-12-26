from rest_framework import serializers
from .models import RiderProfile
class RiderLocationSerializer(serializers.Serializer):
    latitude = serializers.FloatField(min_value=-90, max_value=90)
    longitude = serializers.FloatField(min_value=-180, max_value=180)
class RiderProfileSerializer(serializers.ModelSerializer):
    is_online = serializers.BooleanField(read_only=True)
    class Meta: model = RiderProfile; fields = ["id","user","is_available","capacity","active_orders","latitude","longitude","last_location_at","is_online"]
