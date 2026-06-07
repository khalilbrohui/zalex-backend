from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from accounts.models import CustomUser, UserProfile
from .exceptions import CustomValidationError


class OTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class OTPVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        # Check if email and password are provided
        if not email or not password:
            raise CustomValidationError(
                "Email and password are required",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Fetch user based on email
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            raise CustomValidationError(
                "Invalid credentials", status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Authenticate using the fetched user's username
        user = authenticate(email=email, password=password)
        if user is None:
            raise CustomValidationError(
                "Invalid credentials", status_code=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_verified:
            raise CustomValidationError(
                "Email is not verified", status_code=status.HTTP_403_FORBIDDEN
            )

        if not user.is_active:
            raise CustomValidationError(
                "Account is inactive", status_code=status.HTTP_403_FORBIDDEN
            )

        # If authentication is successful, include the user in validated data
        data["user"] = user
        return data


class SocialLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=True)

    def validate_email(self, value):
        # Validate the email format but don't check if the user exists
        if not value:
            raise serializers.ValidationError("Email is required.")
        return value

    def update_username(self, user, username):
        """
        Update the username if provided.
        """
        if username:
            user.username = username
            user.save()  # Save the updated username
        return user


# Define the response schemas
class UserResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()


class SocialLoginResponseSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    access = serializers.CharField()
    message = serializers.CharField()
    user = UserResponseSerializer()


class ErrorResponseSerializer(serializers.Serializer):
    error = serializers.CharField()
    info = serializers.CharField(required=False)


class SignupSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = CustomUser
        fields = ["username", "email", "password", "address", "phone_number"]

    def validate(self, data):
        if not data.get("email"):
            # print("Invalid email------")
            raise CustomValidationError(
                "Email is required", status_code=status.HTTP_400_BAD_REQUEST
            )

        if CustomUser.objects.filter(email=data["email"]).exists():
            # print("Already in use email------")
            raise CustomValidationError(
                "Email is already in use", status_code=status.HTTP_409_CONFLICT
            )

        if CustomUser.objects.filter(username=data["username"]).exists():
            # print("Already taken------")
            raise CustomValidationError(
                "Username is already taken", status_code=status.HTTP_409_CONFLICT
            )

        return data

    def create(self, validated_data):
        address = validated_data.pop("address", None)
        phone_number = validated_data.pop("phone_number", None)
        user = CustomUser.objects.create_user(**validated_data)

        UserProfile.objects.create(
            user=user, address=address, phone_number=phone_number
        )

        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data["new_password"] != data["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match")
        return data

    def save(self, user):
        user.set_password(self.validated_data["new_password"])
        user.save()
