
from django.urls import path

from .views import (
    RiderOffersView,
    AcceptOfferView,
    DispatchOrderView,
)

urlpatterns = [
    path(
        "orders/<uuid:order_id>/start/",
        DispatchOrderView.as_view(),
        name="dispatch-order",
    ),
    path(
        "riders/<int:rider_id>/offers/",
        RiderOffersView.as_view(),
        name="rider-offers",
    ),
    path(
        "riders/<int:rider_id>/offers/<uuid:offer_id>/accept/",
        AcceptOfferView.as_view(),
        name="accept-offer",
    ),
]
