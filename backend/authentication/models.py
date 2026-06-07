import random
import string
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone
from datetime import datetime, timedelta
import uuid

User = get_user_model()


class OTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_expired(self):
        return timezone.now() > self.expires_at

    def generate_otp(self):
        self.otp = "".join(random.choices(string.digits, k=6))
        self.created_at = timezone.now()
        self.expires_at = self.created_at + timedelta(minutes=5)
        self.save()

    def save(self, *args, **kwargs):
        if not self.expires_at:
            # Set expires_at to 5 minutes from the time the OTP is created
            self.expires_at = timezone.now() + timedelta(minutes=5)
        super().save(*args, **kwargs)


def create_otp(email):
    otp = OTP(email=email)
    otp.generate_otp()
    return otp


class VerificationToken(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(hours=24)
