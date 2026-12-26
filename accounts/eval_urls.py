from django.urls import path
from .views import EvalActorsView
urlpatterns = [path("actors", EvalActorsView.as_view())]
