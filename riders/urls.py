from django.urls import path
from .views import RiderListView, RiderLocationView

urlpatterns = [
    path("", RiderListView.as_view(), name="rider-list"),
    path(
        "<int:rider_id>/location/",
        RiderLocationView.as_view(),
        name="rider-location",
    ),
]
