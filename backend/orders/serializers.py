from typing import Any, Dict, Optional
from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from products.serializers import Product
from shipping.serializers import ShippingAddressSerializer, DeliverySerializer
from shipping.models import ShippingAddress, Delivery
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = OrderItem
        fields = ["product", "quantity", "price"]


class OrderSerializer(serializers.ModelSerializer):
    shipping_address = serializers.SerializerMethodField()
    delivery = serializers.SerializerMethodField()
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "order_date",
            "status",
            "total_amount",
            "delivery",
            "shipping_address",
            "items",
            "created_at",
            "updated_at",
        ]
        extra_kwargs = {"delivery": {"read_only": True}}

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        order = Order.objects.create(**validated_data)
        delivery_data = {
            "order": order,
            "status": "pending",
        }
        Delivery.objects.create(**delivery_data)
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        return order

    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if items_data:
            instance.items.all().delete()
            for item_data in items_data:
                OrderItem.objects.create(order=instance, **item_data)

        return instance

    @extend_schema_field(ShippingAddressSerializer())
    def get_shipping_address(self, obj: Order) -> Optional[Dict[str, Any]]:
        """Return the shipping address for the order."""
        shipping_address = ShippingAddress.objects.filter(user=obj.user).first()
        return (
            ShippingAddressSerializer(shipping_address).data
            if shipping_address
            else None
        )

    @extend_schema_field(DeliverySerializer())
    def get_delivery(self, obj: Order) -> Optional[Dict[str, Any]]:
        """Return the delivery information for the order."""
        delivery = Delivery.objects.filter(order=obj).first()
        return DeliverySerializer(delivery).data if delivery else None
