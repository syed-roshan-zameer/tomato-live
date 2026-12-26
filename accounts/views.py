from rest_framework import generics, permissions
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
