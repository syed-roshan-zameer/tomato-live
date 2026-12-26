from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    CUSTOMER = "CUSTOMER"
    RIDER = "RIDER"
    RESTAURANT = "RESTAURANT"
    ADMIN = "ADMIN"
    ROLE_CHOICES = [(x, x.title()) for x in [CUSTOMER, RIDER, RESTAURANT, ADMIN]]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=CUSTOMER)
    phone = models.CharField(max_length=20, blank=True)
