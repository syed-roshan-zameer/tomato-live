from django.urls import path
from .views import OrderListCreateView, OrderDetailView, OrderStatusView
urlpatterns = [
    path("", OrderListCreateView.as_view()),
    path("<uuid:order_id>/", OrderDetailView.as_view()),
    path("<uuid:order_id>/status", OrderStatusView.as_view()),
]
