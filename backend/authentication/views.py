import logging
from django.core.mail import EmailMessage
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.http import HttpResponse
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.shortcuts import render
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.generic import TemplateView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework import status
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import CustomUser, CustomUserSerializer
from .exceptions import CustomValidationError
from .serializers import (
    SocialLoginSerializer,
    SocialLoginResponseSerializer,
    ErrorResponseSerializer,
    PasswordResetRequestSerializer,
    OTPVerificationSerializer,
    OTPRequestSerializer,
)
from .serializers import LoginSerializer, SignupSerializer
from .utils import send_verification_email, send_otp_email, verify_otp

User = get_user_model()

logger = logging.getLogger(__name__)


def delete_account_view(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            user = CustomUser.objects.get(email=email)
            user.delete()
            messages.success(request, "Your account has been successfully deleted.")
        except CustomUser.DoesNotExist:
            messages.error(request, "No account found with this email address.")

    return render(request, "delete_confirmation.html")


class RequestOTPView(APIView):
    permission_classes = [AllowAny]
    serializer_class = OTPRequestSerializer  # Add this line

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "email": openapi.Schema(
                    type=openapi.TYPE_STRING, format=openapi.FORMAT_EMAIL
                )
            },
            required=["email"],
        ),
        responses={
            200: openapi.Response(
                description="OTP sent to your email.",
                examples={"application/json": {"detail": "OTP sent to your email."}},
            ),
            400: openapi.Response(
                description="Bad Request",
                examples={"application/json": {"email": ["This field is required."]}},
            ),
        },
    )
    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        logger.info(f"Request OTP for email: {email}")
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"detail": "User with this email does not exist."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        send_otp_email(user)
        return Response(
            {"detail": "OTP sent to your email."}, status=status.HTTP_200_OK
        )


class VerifyOTPView(APIView):
    serializer_class = OTPVerificationSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "otp": openapi.Schema(type=openapi.TYPE_STRING, max_length=6),
                "email": openapi.Schema(
                    type=openapi.TYPE_STRING, format=openapi.FORMAT_EMAIL
                ),
            },
            required=["otp", "email"],
        ),
        responses={
            200: openapi.Response(
                description="OTP verified successfully.",
                examples={"application/json": {"detail": "OTP verified successfully."}},
            ),
            400: openapi.Response(
                description="Invalid OTP or bad request.",
                examples={"application/json": {"detail": "Invalid OTP."}},
            ),
        },
    )
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            otp = serializer.validated_data["otp"]
            email = serializer.validated_data["email"]

            try:
                user = CustomUser.objects.get(email=email)
            except CustomUser.DoesNotExist:
                return Response(
                    {"detail": "Email not found."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Verify the OTP using your logic
            if verify_otp(email, otp):  # Implement this function
                return Response(
                    {"detail": "OTP verified successfully."}, status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {"detail": "Invalid OTP."}, status=status.HTTP_400_BAD_REQUEST
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_id="User Login",
        operation_description="Authenticate a user and log them in.",
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)

            user = serializer.validated_data["user"]
            refresh = RefreshToken.for_user(user)

            response_data = {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "message": "Login successful",
                "is_verified": user.is_verified,
                "user": CustomUserSerializer(user).data,
            }
            return Response(response_data, status=status.HTTP_200_OK)

        except CustomValidationError as e:
            return Response(
                {"error": str(e)},
                status=e.status_code,
            )

        except serializer.ValidationError as e:
            return Response(
                {"error": "Invalid credentials", "details": e.detail},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        except KeyError as e:
            return Response(
                {"error": f"Missing field: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            return Response(
                {
                    "error": "An unexpected error occurred. Please try again later.",
                    "info": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class SocialLoginView(generics.GenericAPIView):
    serializer_class = SocialLoginSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_id="Social Login",
        operation_description=(
            "Authenticate a user using social login (e.g., Gmail). If the user does not exist, create an account."
        ),
        request_body=SocialLoginSerializer,
        responses={
            200: SocialLoginResponseSerializer,
            404: openapi.Response(
                description="User not found", schema=ErrorResponseSerializer
            ),
            500: openapi.Response(
                description="Unexpected error", schema=ErrorResponseSerializer
            ),
        },
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
            email = serializer.validated_data["email"]
            username = serializer.validated_data.get("username")

            # Try to get the user by email
            user = CustomUser.objects.get(email=email)

            # Update username if provided
            user = serializer.update_username(user, username)

        except CustomUser.DoesNotExist:
            # Create a new user if they do not exist
            username = (
                username or email.split("@")[0]
            )  # Generate a username if not provided
            user = CustomUser.objects.create_user(
                email=email,
                username=username,
                password=None,  # No password for social login users
            )

        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred.", "info": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # Issue JWT tokens for the user
        refresh = RefreshToken.for_user(user)
        response_data = {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "message": "Social login successful",
            "user": CustomUserSerializer(user).data,
        }
        return Response(response_data, status=status.HTTP_200_OK)


class SignupView(generics.CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]  # Ensure the request content type is JSON

    @swagger_auto_schema(
        operation_id="User Signup", operation_description="Create a new user account."
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                    "message": "Signup successful",
                    "user": CustomUserSerializer(user).data,
                },
                status=status.HTTP_201_CREATED,
            )
        except CustomValidationError as e:
            logger.error(f"Custom validation error during signup: {e}")
            return Response({"error": str(e)}, status=e.status_code)
        except ValidationError as e:
            logger.error(f"Validation error during signup: {e}")
            return Response({"error": e.detail}, status=status.HTTP_400_BAD_REQUEST)
        except IntegrityError as e:
            logger.error(f"Database integrity error during signup: {e}")
            return Response(
                {"error": "A user with this information already exists."},
                status=status.HTTP_409_CONFLICT,
            )
        except Exception as e:
            logger.error(f"Unexpected error during signup: {e}")
            return Response(
                {"error": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class PasswordResetRequestView(generics.GenericAPIView):
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_id="Password Reset Request",
        operation_description="Request a password reset email to be sent.",
        responses={200: "Password reset email sent"},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            email = serializer.validated_data.get("email")

            try:
                user = CustomUser.objects.get(email=email)
            except CustomUser.DoesNotExist:
                return Response(
                    {"error": "User with this email does not exist"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Generate token and send email
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            password_reset_link = request.build_absolute_uri(
                reverse(
                    "password_reset_confirm", kwargs={"uidb64": uid, "token": token}
                )
            )
            context = {
                "user": user,
                "password_reset_link": password_reset_link,
            }
            subject = "Password Reset Request"
            message = render_to_string("password_reset_email.html", context)
            email_message = EmailMessage(
                subject=subject,
                body=message,
                from_email="zalexbis@gmail.com",
                to=[email],
            )
            email_message.content_subtype = "html"  # Important for HTML content
            email_message.send()

            return Response(
                {"message": "Password reset email sent"}, status=status.HTTP_200_OK
            )
        except Exception as e:
            print(e)
            return Response(
                {"error": "An unexpected error occurred: " + str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class PasswordResetConfirmView(TemplateView):
    template_name = "password_reset_form.html"

    def get(self, request, uidb64, token, *args, **kwargs):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = CustomUser.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            return self.render_to_response({"uidb64": uidb64, "token": token})
        else:
            return render(request, "password_reset_invalid.html", status=400)

    def post(self, request, uidb64, token, *args, **kwargs):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = CustomUser.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            new_password1 = request.POST.get("new_password1")
            new_password2 = request.POST.get("new_password2")

            if new_password1 == new_password2:
                user.set_password(new_password1)
                user.save()
                messages.success(request, "Your password has been reset successfully.")
                return render(request, "password_reset_success.html")
            else:
                messages.error(request, "Passwords do not match.")
                return self.render_to_response({"uidb64": uidb64, "token": token})
        else:
            return render(request, "password_reset_invalid.html", status=400)


@login_required
def request_verification_email(request):
    user = request.user
    if user.is_verified:
        return HttpResponse("Your account is already verified.", status=400)

    send_verification_email(user)
    return HttpResponse("Verification email sent successfully.")
