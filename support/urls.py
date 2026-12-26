from django.urls import path
from .views import SupportAskView
urlpatterns=[path("ask",SupportAskView.as_view())]
