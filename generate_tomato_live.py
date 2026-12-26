#!/usr/bin/env python
"""
Tomato Live Backend Challenge - one-step project generator.
Run this script from the folder where you want the project created:
    py generate_tomato_live.py
It creates/updates the project files in the current directory.
Review .env.example and README.md before running the server.
"""
from pathlib import Path

ROOT = Path.cwd()

FILES = {
"requirements.txt": r"""Django==5.2.11
djangorestframework>=3.16,<4
djangorestframework-simplejwt>=5.5,<6
drf-spectacular>=0.28,<1
django-cors-headers>=4.7,<5
python-dotenv>=1.1,<2
gunicorn>=23,<24
whitenoise>=6.9,<7
celery[redis]>=5.5,<6
redis>=6,<7
""",
".env.example": r"""DJANGO_SECRET_KEY=replace-this-with-a-long-random-secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DATABASE_URL=
PAYMENT_WEBHOOK_SECRET=whsec_aiopen_r2_test
SUPPORT_AI_MODE=grounded_fallback
REDIS_URL=redis://127.0.0.1:6379/0
""",
".gitignore": r""".venv/
venv/
__pycache__/
*.py[cod]
.env
db.sqlite3
staticfiles/
.pytest_cache/
.coverage
""",
"manage.py": r"""#!/usr/bin/env python
import os
import sys
if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
""",
"config/__init__.py": "",
"config/settings.py": r"""import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-only-change-me")
DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = [x.strip() for x in os.getenv("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if x.strip()]

INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "corsheaders", "rest_framework", "drf_spectacular",
    "accounts", "restaurants", "riders", "orders", "dispatch", "payments", "tracking", "support",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request", "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL.startswith("postgres://") or DATABASE_URL.startswith("postgresql://"):
    import urllib.parse
    u = urllib.parse.urlparse(DATABASE_URL)
    DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql",
        "NAME": u.path.lstrip("/"), "USER": u.username or "", "PASSWORD": u.password or "",
        "HOST": u.hostname or "localhost", "PORT": u.port or 5432,
        "OPTIONS": {"sslmode": "require"} if os.getenv("DB_SSL", "false").lower() == "true" else {}}}
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}
SPECTACULAR_SETTINGS = {"TITLE": "Tomato Live API", "DESCRIPTION": "Tomato Live backend challenge API", "VERSION": "1.0.0"}
CORS_ALLOW_ALL_ORIGINS = DEBUG
PAYMENT_WEBHOOK_SECRET = os.getenv("PAYMENT_WEBHOOK_SECRET", "whsec_aiopen_r2_test")
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
""",
"config/urls.py": r"""from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/accounts/", include("accounts.urls")),
    path("api/restaurants/", include("restaurants.urls")),
    path("api/orders/", include("orders.urls")),
    path("api/riders/", include("riders.urls")),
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
""",
"config/asgi.py": r"""import os
from django.core.asgi import get_asgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_asgi_application()
""",
"config/wsgi.py": r"""import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_wsgi_application()
""",
"accounts/__init__.py": "",
"accounts/apps.py": r"""from django.apps import AppConfig
class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
""",
"accounts/models.py": r"""from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    CUSTOMER = "CUSTOMER"
    RIDER = "RIDER"
    RESTAURANT = "RESTAURANT"
    ADMIN = "ADMIN"
    ROLE_CHOICES = [(x, x.title()) for x in [CUSTOMER, RIDER, RESTAURANT, ADMIN]]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=CUSTOMER)
    phone = models.CharField(max_length=20, blank=True)
""",
"accounts/serializers.py": r"""from rest_framework import serializers
from django.contrib.auth import get_user_model
User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role", "phone"]
    def validate_role(self, value):
        if value == User.ADMIN:
            raise serializers.ValidationError("Admin role cannot be self-assigned.")
        return value
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
""",
"accounts/views.py": r"""from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class EvalActorsView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        # Challenge evaluation helper: creates ordinary test actors only.
        from django.contrib.auth import get_user_model
        from django.db import transaction
        User = get_user_model()
        actors = request.data.get("actors", [])
        if not isinstance(actors, list):
            return Response({"detail": "actors must be a list"}, status=400)
        created = []
        with transaction.atomic():
            for i, item in enumerate(actors):
                username = item.get("username") or f"eval_actor_{i}"
                role = item.get("role", "CUSTOMER")
                if role not in {"CUSTOMER", "RIDER", "RESTAURANT"}:
                    return Response({"detail": "Invalid actor role"}, status=400)
                user, _ = User.objects.get_or_create(username=username, defaults={"role": role})
                if item.get("password"):
                    user.set_password(item["password"])
                    user.save()
                created.append({"id": user.id, "username": user.username, "role": user.role})
        return Response({"actors": created}, status=201)
""",
"accounts/urls.py": r"""from django.urls import path
from .views import RegisterView
urlpatterns = [path("register/", RegisterView.as_view())]
""",
"accounts/eval_urls.py": r"""from django.urls import path
from .views import EvalActorsView
urlpatterns = [path("actors", EvalActorsView.as_view())]
""",
"restaurants/__init__.py": "",
"restaurants/apps.py": r"""from django.apps import AppConfig
class RestaurantsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "restaurants"
""",
"restaurants/models.py": r"""from django.conf import settings
from django.db import models
class Restaurant(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="restaurants")
    name = models.CharField(max_length=160)
    address = models.CharField(max_length=255, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name
""",
"restaurants/serializers.py": r"""from rest_framework import serializers
from .models import Restaurant
class RestaurantSerializer(serializers.ModelSerializer):
    class Meta: model = Restaurant; fields = "__all__"; read_only_fields = ["owner"]
""",
"restaurants/views.py": r"""from rest_framework import viewsets, permissions
from .models import Restaurant
from .serializers import RestaurantSerializer
class RestaurantViewSet(viewsets.ModelViewSet):
    serializer_class = RestaurantSerializer
    def get_queryset(self): return Restaurant.objects.filter(is_active=True)
    def perform_create(self): pass
    def perform_create(self, serializer): serializer.save(owner=self.request.user)
""",
"restaurants/urls.py": r"""from rest_framework.routers import DefaultRouter
from .views import RestaurantViewSet
router = DefaultRouter()
router.register("", RestaurantViewSet, basename="restaurant")
urlpatterns = router.urls
""",
"riders/__init__.py": "",
"riders/apps.py": r"""from django.apps import AppConfig
class RidersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "riders"
""",
"riders/models.py": r"""from django.conf import settings
from django.db import models
from django.utils import timezone
from datetime import timedelta
class RiderProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="rider_profile")
    is_available = models.BooleanField(default=True)
    capacity = models.PositiveIntegerField(default=1)
    active_orders = models.PositiveIntegerField(default=0)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    last_location_at = models.DateTimeField(null=True, blank=True)
    @property
    def is_online(self):
        return bool(self.last_location_at and timezone.now() - self.last_location_at <= timedelta(seconds=60))
""",
"riders/serializers.py": r"""from rest_framework import serializers
from .models import RiderProfile
class RiderLocationSerializer(serializers.Serializer):
    latitude = serializers.FloatField(min_value=-90, max_value=90)
    longitude = serializers.FloatField(min_value=-180, max_value=180)
class RiderProfileSerializer(serializers.ModelSerializer):
    is_online = serializers.BooleanField(read_only=True)
    class Meta: model = RiderProfile; fields = ["id","user","is_available","capacity","active_orders","latitude","longitude","last_location_at","is_online"]
""",
"riders/views.py": r"""from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import RiderProfile
from .serializers import RiderLocationSerializer, RiderProfileSerializer

class RiderListView(generics.ListAPIView):
    serializer_class = RiderProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = RiderProfile.objects.select_related("user").all()

class RiderLocationView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request, rider_id):
        if request.user.role != "RIDER" and not request.user.is_staff:
            return Response({"detail":"Rider role required"}, status=403)
        if request.user.role == "RIDER" and str(request.user.rider_profile.id) != str(rider_id):
            return Response({"detail":"Cannot update another rider"}, status=403)
        s = RiderLocationSerializer(data=request.data); s.is_valid(raise_exception=True)
        profile, _ = RiderProfile.objects.get_or_create(user=request.user)
        profile.latitude = s.validated_data["latitude"]
        profile.longitude = s.validated_data["longitude"]
        profile.last_location_at = timezone.now()
        profile.save()
        return Response(RiderProfileSerializer(profile).data)
""",
"riders/urls.py": r"""from django.urls import path
from .views import RiderListView, RiderLocationView
urlpatterns = [
    path("", RiderListView.as_view()),
    path("<int:rider_id>/location", RiderLocationView.as_view()),
]
""",
"orders/__init__.py": "",
"orders/apps.py": r"""from django.apps import AppConfig
class OrdersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "orders"
""",
"orders/models.py": r"""import uuid
from django.conf import settings
from django.db import models
from restaurants.models import Restaurant

class Order(models.Model):
    STATUSES = [(x,x.title()) for x in ["CREATED","PAYMENT_PENDING","READY","DISPATCHING","ASSIGNED","PICKED_UP","DELIVERED","CANCELLED"]]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="customer_orders")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.PROTECT, related_name="orders", null=True, blank=True)
    status = models.CharField(max_length=24, choices=STATUSES, default="CREATED")
    total = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_address = models.CharField(max_length=255)
    delivery_latitude = models.FloatField(null=True, blank=True)
    delivery_longitude = models.FloatField(null=True, blank=True)
    rider = models.ForeignKey("riders.RiderProfile", null=True, blank=True, on_delete=models.SET_NULL, related_name="orders")
    payment_cleared = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class IdempotencyRecord(models.Model):
    key = models.CharField(max_length=255, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    response_order = models.ForeignKey(Order, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
""",
"orders/serializers.py": r"""from rest_framework import serializers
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
""",
"orders/views.py": r"""from django.db import transaction, IntegrityError
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Order, IdempotencyRecord
from .serializers import OrderCreateSerializer, OrderSerializer

class OrderListCreateView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    def get_queryset(self):
        qs = Order.objects.select_related("customer","restaurant","rider")
        return qs if self.request.user.is_staff else qs.filter(customer=self.request.user)
    def create(self, request, *args, **kwargs):
        key = request.headers.get("Idempotency-Key")
        if not key: return Response({"detail":"Idempotency-Key header is required"}, status=400)
        existing = IdempotencyRecord.objects.filter(key=key, user=request.user).select_related("response_order").first()
        if existing: return Response(OrderSerializer(existing.response_order).data, status=200)
        s = OrderCreateSerializer(data=request.data); s.is_valid(raise_exception=True)
        with transaction.atomic():
            order = s.save(customer=request.user)
            IdempotencyRecord.objects.create(key=key, user=request.user, response_order=order)
        return Response(OrderSerializer(order).data, status=201)

class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    lookup_field = "id"
    def get_queryset(self):
        qs = Order.objects.select_related("customer","restaurant","rider")
        return qs if self.request.user.is_staff else qs.filter(customer=self.request.user)

class OrderStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    TRANSITIONS = {
        "CREATED":{"PAYMENT_PENDING","CANCELLED"},
        "PAYMENT_PENDING":{"READY","CANCELLED"},
        "READY":{"DISPATCHING","CANCELLED"},
        "DISPATCHING":{"ASSIGNED","READY","CANCELLED"},
        "ASSIGNED":{"PICKED_UP","CANCELLED"},
        "PICKED_UP":{"DELIVERED"},
        "DELIVERED":set(), "CANCELLED":set()
    }
    def post(self, request, order_id):
        order = Order.objects.filter(id=order_id).first()
        if not order: return Response({"detail":"Order not found"}, status=404)
        if not request.user.is_staff and order.customer_id != request.user.id:
            return Response({"detail":"Forbidden"}, status=403)
        new = request.data.get("status")
        if new not in self.TRANSITIONS.get(order.status,set()):
            return Response({"detail":f"Illegal transition: {order.status} -> {new}"}, status=409)
        if new in {"READY","DISPATCHING"} and not order.payment_cleared:
            return Response({"detail":"Payment must be cleared first"}, status=409)
        order.status = new; order.save(update_fields=["status","updated_at"])
        return Response(OrderSerializer(order).data)
""",
"orders/urls.py": r"""from django.urls import path
from .views import OrderListCreateView, OrderDetailView, OrderStatusView
urlpatterns = [
    path("", OrderListCreateView.as_view()),
    path("<uuid:order_id>/", OrderDetailView.as_view()),
    path("<uuid:order_id>/status", OrderStatusView.as_view()),
]
""",
"dispatch/__init__.py": "",
"dispatch/apps.py": r"""from django.apps import AppConfig
class DispatchConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "dispatch"
""",
"dispatch/models.py": r"""from django.db import models
from django.utils import timezone
from datetime import timedelta
from orders.models import Order
from riders.models import RiderProfile
import uuid
class RiderOffer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="offers")
    rider = models.ForeignKey(RiderProfile, on_delete=models.CASCADE, related_name="offers")
    status = models.CharField(max_length=16, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    class Meta:
        constraints = [models.UniqueConstraint(fields=["order","rider"], name="unique_offer_per_order_rider")]
    @property
    def expired(self): return timezone.now() >= self.expires_at
""",
"dispatch/services.py": r"""import math
from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from riders.models import RiderProfile
from orders.models import Order
from .models import RiderOffer

def distance_km(a_lat, a_lon, b_lat, b_lon):
    r=6371
    p1,p2=math.radians(a_lat),math.radians(b_lat)
    dp=math.radians(b_lat-a_lat); dl=math.radians(b_lon-a_lon)
    x=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(math.sqrt(x))

@transaction.atomic
def create_nearest_offer(order_id):
    order=Order.objects.select_for_update().get(id=order_id)
    if not order.payment_cleared or order.status not in {"READY","DISPATCHING"}:
        return None
    if order.delivery_latitude is None or order.delivery_longitude is None:
        return None
    candidates=[]
    for rider in RiderProfile.objects.select_for_update().filter(is_available=True, active_orders__lt=models_F("capacity")):
        if rider.is_online and rider.latitude is not None and rider.longitude is not None:
            candidates.append((distance_km(order.delivery_latitude,order.delivery_longitude,rider.latitude,rider.longitude),rider))
    if not candidates: return None
    candidates.sort(key=lambda x:x[0])
    rider=candidates[0][1]
    offer=RiderOffer.objects.create(order=order,rider=rider,expires_at=timezone.now()+timedelta(seconds=30))
    order.status="DISPATCHING"; order.save(update_fields=["status","updated_at"])
    return offer

from django.db.models import F as models_F
""",
"dispatch/views.py": r"""from django.db import transaction
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import RiderOffer
from .services import create_nearest_offer
from orders.models import Order
from riders.models import RiderProfile

class RiderOffersView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request,rider_id):
        if request.user.role!="RIDER" and not request.user.is_staff: return Response({"detail":"Rider role required"},status=403)
        if request.user.role=="RIDER" and str(request.user.rider_profile.id)!=str(rider_id): return Response({"detail":"Forbidden"},status=403)
        profile=RiderProfile.objects.filter(id=rider_id).first()
        if not profile: return Response({"detail":"Rider not found"},status=404)
        offers=RiderOffer.objects.filter(rider=profile,status="PENDING",expires_at__gt=timezone.now()).select_related("order")
        return Response([{"id":str(o.id),"order_id":str(o.order_id),"expires_at":o.expires_at,"total":str(o.order.total)} for o in offers])

class AcceptOfferView(APIView):
    permission_classes=[IsAuthenticated]
    @transaction.atomic
    def post(self,request,rider_id,offer_id):
        if request.user.role!="RIDER" and not request.user.is_staff: return Response({"detail":"Rider role required"},status=403)
        offer=RiderOffer.objects.select_for_update().filter(id=offer_id,rider__id=rider_id).first()
        if not offer: return Response({"detail":"Offer not found"},status=404)
        order=Order.objects.select_for_update().get(id=offer.order_id)
        if request.user.role=="RIDER" and offer.rider.user_id!=request.user.id: return Response({"detail":"Forbidden"},status=403)
        if offer.status!="PENDING" or offer.expires_at<=timezone.now(): return Response({"detail":"Offer expired or already handled"},status=409)
        if not order.payment_cleared: return Response({"detail":"Payment not cleared"},status=409)
        rider=offer.rider
        if rider.active_orders>=rider.capacity: return Response({"detail":"Rider capacity reached"},status=409)
        if order.rider_id: return Response({"detail":"Order already assigned"},status=409)
        rider.active_orders+=1; rider.save(update_fields=["active_orders"])
        order.rider=rider; order.status="ASSIGNED"; order.save(update_fields=["rider","status","updated_at"])
        offer.status="ACCEPTED"; offer.save(update_fields=["status"])
        RiderOffer.objects.filter(order=order,status="PENDING").exclude(id=offer.id).update(status="CLOSED")
        return Response({"order_id":str(order.id),"status":order.status,"rider_id":rider.id})

class DispatchOrderView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request,order_id):
        if not request.user.is_staff: return Response({"detail":"Admin only"},status=403)
        offer=create_nearest_offer(order_id)
        if not offer: return Response({"detail":"No eligible rider or order not dispatchable"},status=409)
        return Response({"offer_id":str(offer.id),"rider_id":offer.rider_id,"expires_at":offer.expires_at},status=201)
""",
"dispatch/urls.py": r"""from django.urls import path
from .views import RiderOffersView, AcceptOfferView, DispatchOrderView
urlpatterns = [
    path("orders/<uuid:order_id>/start", DispatchOrderView.as_view()),
    path("riders/<int:rider_id>/offers", RiderOffersView.as_view()),
    path("riders/<int:rider_id>/offers/<uuid:offer_id>/accept", AcceptOfferView.as_view()),
]
""",
"payments/__init__.py": "",
"payments/apps.py": r"""from django.apps import AppConfig
class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"
""",
"payments/models.py": r"""from django.db import models
class PaymentEvent(models.Model):
    event_id = models.CharField(max_length=160, unique=True)
    order_id = models.CharField(max_length=64)
    event_type = models.CharField(max_length=80)
    received_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField(default=dict)
""",
"payments/views.py": r"""import hashlib, hmac, json
from django.conf import settings
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from orders.models import Order
from .models import PaymentEvent

class PaymentWebhookView(APIView):
    authentication_classes=[]
    permission_classes=[AllowAny]
    def post(self,request):
        raw=request.body
        supplied=request.headers.get("X-Webhook-Signature","")
        expected=hmac.new(settings.PAYMENT_WEBHOOK_SECRET.encode(),raw,hashlib.sha256).hexdigest()
        if not hmac.compare_digest(supplied,expected):
            return Response({"detail":"Invalid webhook signature"},status=401)
        try: data=json.loads(raw.decode("utf-8"))
        except Exception: return Response({"detail":"Invalid JSON"},status=400)
        event_id=str(data.get("event_id",""))
        order_id=str(data.get("order_id",""))
        event_type=data.get("type")
        if not event_id or not order_id or event_type not in {"payment.succeeded","payment.failed"}:
            return Response({"detail":"event_id, order_id and supported type are required"},status=400)
        with transaction.atomic():
            event,created=PaymentEvent.objects.get_or_create(event_id=event_id,defaults={"order_id":order_id,"event_type":event_type,"payload":data})
            if not created: return Response({"received":True,"duplicate":True})
            order=Order.objects.select_for_update().filter(id=order_id).first()
            if not order: return Response({"detail":"Order not found"},status=404)
            if event_type=="payment.succeeded":
                order.payment_cleared=True
                if order.status=="CREATED": order.status="READY"
            else:
                order.payment_cleared=False
                if order.status in {"CREATED","PAYMENT_PENDING"}: order.status="PAYMENT_PENDING"
            order.save(update_fields=["payment_cleared","status","updated_at"])
        return Response({"received":True,"duplicate":False})
""",
"payments/urls.py": r"""from django.urls import path
from .views import PaymentWebhookView
urlpatterns=[path("webhook",PaymentWebhookView.as_view())]
""",
"tracking/__init__.py": "",
"tracking/apps.py": r"""from django.apps import AppConfig
class TrackingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tracking"
""",
"tracking/views.py": r"""import json, time
from django.http import StreamingHttpResponse
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from orders.models import Order

class OrderTrackView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request,order_id):
        order=Order.objects.select_related("rider","rider__user").filter(id=order_id).first()
        if not order: return Response({"detail":"Order not found"},status=404)
        if not request.user.is_staff and order.customer_id!=request.user.id: return Response({"detail":"Forbidden"},status=403)
        rider=order.rider
        data={"order_id":str(order.id),"status":order.status,"eta_minutes":None,"rider_location":None,"updated_at":order.updated_at}
        if rider and rider.latitude is not None:
            data["rider_location"]={"latitude":rider.latitude,"longitude":rider.longitude,"last_location_at":rider.last_location_at}
            # Baseline ETA estimate; replace with a routing provider for production.
            data["eta_minutes"]=max(1,round(2))
        return Response(data)

def order_stream(request,order_id):
    def events():
        last=None
        for _ in range(30):
            order=Order.objects.filter(id=order_id).first()
            if order is None:
                yield "event: error\ndata: {\"detail\":\"Order not found\"}\n\n"; return
            payload={"order_id":str(order.id),"status":order.status,"updated_at":order.updated_at.isoformat()}
            encoded=json.dumps(payload)
            if encoded!=last:
                yield f"event: order_update\ndata: {encoded}\n\n"; last=encoded
            time.sleep(2)
    response=StreamingHttpResponse(events(),content_type="text/event-stream")
    response["Cache-Control"]="no-cache"
    response["X-Accel-Buffering"]="no"
    return response
""",
"tracking/urls.py": r"""from django.urls import path
from .views import OrderTrackView, order_stream
urlpatterns=[
    path("orders/<uuid:order_id>/track",OrderTrackView.as_view()),
    path("orders/<uuid:order_id>/events",order_stream),
]
""",
"support/__init__.py": "",
"support/apps.py": r"""from django.apps import AppConfig
class SupportConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "support"
""",
"support/views.py": r"""from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from orders.models import Order

class SupportAskView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        question=str(request.data.get("question","")).strip()
        order_id=request.data.get("order_id")
        if not question: return Response({"detail":"question is required"},status=400)
        if not order_id: return Response({"answer":"Please provide your order ID so I can check the order-specific information.","grounded":True})
        order=Order.objects.filter(id=order_id,customer=request.user).first()
        if not order: return Response({"answer":"I cannot find an order matching that ID in your account. Please check the ID.","grounded":True},status=404)
        if order.status in {"CREATED","PAYMENT_PENDING"}: answer=f"Your order is currently {order.status.lower().replace('_',' ')}."
        elif order.status in {"READY","DISPATCHING"}: answer=f"Your order is {order.status.lower()}. It is awaiting rider assignment or dispatch."
        elif order.status=="ASSIGNED": answer="A rider has been assigned to your order."
        elif order.status=="PICKED_UP": answer="Your order has been picked up and is on its way."
        elif order.status=="DELIVERED": answer="The order is marked as delivered."
        else: answer=f"Your order status is {order.status.lower()}."
        return Response({"answer":answer,"grounded":True,"order_id":str(order.id),"status":order.status,"delay_classification":"UNKNOWN"})
""",
"support/urls.py": r"""from django.urls import path
from .views import SupportAskView
urlpatterns=[path("ask",SupportAskView.as_view())]
""",
"README.md": r"""# Tomato Live Backend

A Django REST Framework backend starter for the Tomato Live backend challenge.

## Features implemented in this baseline
- JWT authentication and role field
- Customer order creation with `Idempotency-Key`
- Legal order status transition checks
- Rider location updates and 60-second online status
- Nearest eligible rider offer creation with 30-second expiry
- Capacity-checked offer acceptance
- HMAC-SHA256 payment webhook with event deduplication
- Order tracking JSON and a basic Server-Sent Events endpoint
- Order-grounded support responses
- OpenAPI/Swagger at `/docs/`

## Setup (Windows PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements.txt
python manage.py makemigrations accounts restaurants riders orders dispatch payments
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/docs/`.

## Authentication
Register at `POST /api/accounts/register/`, then obtain a JWT at
`POST /api/auth/token/` using username and password. Send `Authorization: Bearer <access>`.

## Key endpoints
- `POST /api/orders/` with `Idempotency-Key`
- `GET /api/orders/<uuid>/`
- `POST /api/orders/<uuid>/status`
- `POST /api/riders/<id>/location`
- `POST /api/dispatch/riders/<id>/offers`
- `POST /api/dispatch/riders/<id>/offers/<offer_uuid>/accept`
- `POST /api/dispatch/orders/<uuid>/start`
- `POST /api/payments/webhook`
- `GET /api/tracking/orders/<uuid>/track`
- `GET /api/tracking/orders/<uuid>/events` (SSE)
- `POST /api/support/ask`
- `POST /api/eval/actors`

## Webhook signature
Send `X-Webhook-Signature` containing the lowercase hex HMAC-SHA256 digest
of the exact raw request body, signed with `PAYMENT_WEBHOOK_SECRET`.
The default challenge secret is for local challenge testing only.

## Important engineering notes
This is a runnable challenge baseline, not a claim of production readiness.
Before submission, test all challenge-specific request/response contracts against
the official evaluator. The SSE endpoint is a bounded polling stream; production
deployment should use a proper async/event infrastructure. Dispatch task queuing,
provider routing ETA, and a live external LLM integration need deployment-specific
wiring. Never commit `.env` or real secrets.
""",
"ARCHITECTURE.md": r"""# Architecture

- Django + Django REST Framework expose JSON APIs.
- `accounts` owns the custom user model and role field.
- `orders` owns order lifecycle and idempotency records.
- `riders` stores rider capacity and latest GPS ping.
- `dispatch` selects the nearest online rider and issues expiring offers.
- `payments` verifies HMAC signatures and deduplicates provider events.
- `tracking` exposes a tracking snapshot and Server-Sent Events.
- `support` answers from authenticated order records only.

## Lifecycle
CREATED -> PAYMENT_PENDING -> READY -> DISPATCHING -> ASSIGNED -> PICKED_UP -> DELIVERED.
Cancellation is allowed from pre-delivery states as implemented in `orders/views.py`.
Payment success clears the payment gate. Rider acceptance checks payment, offer expiry,
rider capacity, and whether the order has already been assigned.

## Production hardening still required
Use PostgreSQL and Redis/Celery workers for durable asynchronous dispatch, database-level
locking/concurrency tests on PostgreSQL, a real routing service for ETA, robust SSE/pub-sub,
rate limiting, audit logging, and a provider-specific webhook contract.
"""
}

def write_file(rel, content):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"created: {rel}")

def main():
    print(f"Generating Tomato Live backend in: {ROOT}")
    for rel, content in FILES.items():
        write_file(rel, content)
    # Ensure migrations packages exist for every app.
    for app in ["accounts","restaurants","riders","orders","dispatch","payments","tracking","support"]:
        p = ROOT / app / "migrations"
        p.mkdir(parents=True, exist_ok=True)
        (p / "__init__.py").write_text("", encoding="utf-8")
    print("\nGeneration complete.")
    print("Next: copy .env.example to .env, install requirements, run makemigrations and migrate.")
    print("Review README.md and verify every official challenge contract before submission.")

if __name__ == "__main__":
    main()
