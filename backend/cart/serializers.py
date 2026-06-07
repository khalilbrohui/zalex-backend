from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from typing import List

from .models import Cart, CartItem, Product, SizeOption
from products.serializers import ProductSerializer

# from products.serializers import TagSerializer


class CartItemSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="product.name", read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    product = ProductSerializer(read_only=True)
    description = serializers.CharField(source="product.description", read_only=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, required=True)
    # size_option = serializers.CharField(source="product.size_option", required=False)
    size_option = serializers.CharField(required=False)
    available_size_options = serializers.SerializerMethodField()
    available_color_options = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    tags = serializers.StringRelatedField(
        source="product.tags", many=True, read_only=True
    )

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "product_id",
            "image_url",
            "name",
            "price",
            "size_option",
            "tags",
            "available_size_options",
            "color_option",
            "available_color_options",
            "description",
            "quantity",
            "total_price",
            # "custom_notes",
        ]
        extra_kwargs = {"quantity": {"required": True}}

    @extend_schema_field(serializers.DecimalField(max_digits=10, decimal_places=2))
    def get_total_price(self, obj):
        return obj.get_total_price()

    @extend_schema_field(serializers.CharField)
    def get_image_url(self, obj):
        return obj.product.get_image_url()

    @extend_schema_field(serializers.CharField)
    def get_size_option(self, obj: CartItem):
        return obj.size_option.size

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_available_size_options(self, obj: CartItem) -> List[str]:
        """Return a list of size strings from available_size_options."""
        return [
            size_option.size for size_option in obj.product.available_size_options.all()
        ]

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_available_color_options(self, obj: CartItem) -> List[str]:
        """Return the available color options for the product."""
        return obj.product.available_color_options


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )
    item_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cart
        fields = [
            "id",
            "user",
            "items",
            "total_price",
            "item_count",
            "created_at",
            "updated_at",
        ]


class BulkAddToCartRequestSerializer(serializers.Serializer):
    items = CartItemSerializer(many=True)
