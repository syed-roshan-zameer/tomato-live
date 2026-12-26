from django.urls import path
from .views import OrderTrackView, order_stream
urlpatterns=[
    path("orders/<uuid:order_id>/track",OrderTrackView.as_view()),
    path("orders/<uuid:order_id>/events",order_stream),
]
