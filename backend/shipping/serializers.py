from rest_framework import serializers
from django.conf import settings

from .models import ShippingAddress, Delivery


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = settings.AUTH_USER_MODEL
        fields = ["username", "phone_number"]


class ShippingAddressSerializer(serializers.ModelSerializer):
    username = serializers.CharField(required=False, write_only=True)
    phone_number = serializers.CharField(required=False, write_only=True)

    class Meta:
        model = ShippingAddress
        fields = [
            "id",
            "user",
            "username",
            "phone_number",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
            "created_at",
        ]

    def create(self, validated_data):
        # Extract the user-related data
        username = validated_data.pop("username", None)
        phone_number = validated_data.pop("phone_number", None)

        # Get the current user from the request context
        user = self.context["request"].user

        # Update the user instance if the data is provided
        if username:
            user.username = username
        if phone_number:
            user.phone_number = phone_number
        user.save()

        validated_data.pop('user', None)
        
        # Create the shipping address
        shipping_address = ShippingAddress.objects.create(user=user, **validated_data)
        return shipping_address

    def update(self, instance, validated_data):
        # Extract the user-related data
        username = validated_data.pop("username", None)
        phone_number = validated_data.pop("phone_number", None)

        user = instance.user

        # Update the user instance if the data is provided
        if username:
            user.username = username
        if phone_number:
            user.phone_number = phone_number
        user.save()

        # Update the ShippingAddress instance
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance

    def to_representation(self, instance):
        # Get the original representation
        representation = super().to_representation(instance)

        # Add user-related fields to the representation
        representation["username"] = instance.user.username
        representation["phone_number"] = instance.user.phone_number

        return representation


class DeliverySerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery
        fields = ["id", "order", "status", "delivery_date", "created_at"]
