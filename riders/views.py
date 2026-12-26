from drf_spectacular.utils import extend_schema
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RiderProfile
from .serializers import (
    RiderLocationSerializer,
    RiderProfileSerializer,
)


class RiderListView(generics.ListAPIView):
    serializer_class = RiderProfileSerializer
    permission_classes = [permissions.IsAdminUser]

    queryset = RiderProfile.objects.select_related("user").all()


class RiderLocationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=RiderLocationSerializer,
        responses=RiderProfileSerializer
    )

    def post(self, request, rider_id):

        if request.user.role != "RIDER" and not request.user.is_staff:
            return Response(
                {"detail": "Rider role required"},
                status=403,
            )

        serializer = RiderLocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        profile, _ = RiderProfile.objects.get_or_create(
            user=request.user
        )

        if (
            request.user.role == "RIDER"
            and str(profile.id) != str(rider_id)
        ):
            return Response(
                {"detail": "Cannot update another rider"},
                status=403,
            )

        profile.latitude = serializer.validated_data["latitude"]
        profile.longitude = serializer.validated_data["longitude"]
        profile.last_location_at = timezone.now()

        profile.save()

        return Response(
            RiderProfileSerializer(profile).data
        )
