from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from dispatch.views import DispatchOrderView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/accounts/", include("accounts.urls")),
    path("api/restaurants/", include("restaurants.urls")),
    path("api/orders/", include("orders.urls")),
    path("api/riders/", include("riders.urls")),
    path(
    "api/dispatch/orders/<uuid:order_id>/start",
    DispatchOrderView.as_view(),
    name="dispatch-order-no-slash",
    ),
    path("api/dispatch/", include("dispatch.urls")),
    path("api/payments/", include("payments.urls")),
    path("api/tracking/", include("tracking.urls")),
    # Challenge-compatible route aliases (kept at the requested public paths).
    path("api/riders/<int:rider_id>/offers", __import__("dispatch.views", fromlist=["RiderOffersView"]).RiderOffersView.as_view()),
    path("api/riders/<int:rider_id>/offers/<uuid:offer_id>/accept", __import__("dispatch.views", fromlist=["AcceptOfferView"]).AcceptOfferView.as_view()),
    path("api/orders/<uuid:order_id>/track", __import__("tracking.views", fromlist=["OrderTrackView"]).OrderTrackView.as_view()),
    path("api/support/", include("support.urls")),
    path("api/eval/", include("accounts.eval_urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
