from rest_framework import serializers
from rest_framework import status

from .models import UserProfile, CustomUser


class CustomUserSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(read_only=True)
    email = serializers.EmailField(read_only=True)  # Prevent email from being updated
    username = serializers.CharField()  # Allow username to be updated
    address = serializers.CharField(
        source="userprofile.address", allow_blank=True, required=False
    )
    phone_number = serializers.CharField(
        source="userprofile.phone_number", allow_blank=True, required=False
    )
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = CustomUser
        fields = [
            "user_id",
            "username",
            "email",
            "address",
            "phone_number",
            "created_at",
            "updated_at",
        ]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("userprofile", {})
        address = profile_data.get("address")
        phone_number = profile_data.get("phone_number")

        # Update CustomUser fields
        instance = super().update(instance, validated_data)

        # Update or create UserProfile
        profile, created = UserProfile.objects.get_or_create(user=instance)
        if address:
            profile.address = address
        if phone_number:
            profile.phone_number = phone_number
        profile.save()

        return instance


class EmailUpdateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()

    class Meta:
        model = CustomUser
        fields = ["email"]

    def validate_email(self, value):
        """
        Check if the email is already in use by another user.
        """
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already in use.")
        return value

    def update(self, instance, validated_data):
        instance.email = validated_data.get("email", instance.email)
        instance.save()
        return instance


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = UserProfile
        fields = ["username", "email", "address", "phone_number"]
