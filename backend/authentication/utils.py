import logging
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.conf import settings
from django.core.mail import send_mail
from django.db import models
from django.http import HttpResponse
from django.urls import reverse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import CustomUser
from .models import VerificationToken, OTP

logger = logging.getLogger(__name__)


def send_verification_email(user):
    token = VerificationToken.objects.create(user=user)
    verification_url = reverse("verify-email", kwargs={"token": token.token})
    verification_link = f"{settings.FRONTEND_URL}{verification_url}"

    send_mail(
        "Verify your account",
        f"Click the link to verify your account: {verification_link}",
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )


def send_otp_email(user):
    otp_verification, created = OTP.objects.get_or_create(email=user.email)
    otp_verification.generate_otp()
    otp = otp_verification.otp

    try:
        send_mail(
            "Your OTP Code",
            f"Use this code to verify your account: {otp}",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
    except Exception as e:
        logger.error(f"Failed to send OTP email to {user.email}: {e}")


def verify_otp(email, otp):
    try:
        otp_entry = OTP.objects.get(email=email, otp=otp)
        print(otp_entry)
    except OTP.DoesNotExist:
        print('OTP Does not exist')
        return False

    if otp_entry.is_expired():
        otp_entry.delete()  # Optionally remove expired OTP
        print("OTP Expired")
        return False


    # Mark the user as verified
    try:
        user = CustomUser.objects.get(email=email)
        user.is_verified = True
        user.save()
    except CustomUser.DoesNotExist:
        return False
    print('Correct OTP!!')
    return True
