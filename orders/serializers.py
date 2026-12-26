from rest_framework import serializers
from .models import Order
class OrderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["id","restaurant","total","delivery_address","delivery_latitude","delivery_longitude","status"]
        read_only_fields = ["id","status"]
    def validate_total(self, value):
        if value <= 0: raise serializers.ValidationError("total must be greater than zero")
        return value
class OrderSerializer(serializers.ModelSerializer):
    class Meta: model = Order; fields = ["id","customer","restaurant","status","total","delivery_address","delivery_latitude","delivery_longitude","rider","payment_cleared","created_at","updated_at"]
