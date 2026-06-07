from django.core.cache import cache
from django.urls import reverse
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.reverse import reverse
from typing import Optional, List

from reviews.serializers import ReviewSerializer
from .models import Category, Menu, Product, Tag, SizeOption


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name", "description"]



class SizeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SizeOption
        fields = ["size"]


class ProductSerializer(serializers.ModelSerializer):
    discounted_price = serializers.SerializerMethodField(read_only=True)
    categories = serializers.StringRelatedField(many=True)
    tags = serializers.StringRelatedField(many=True)
    product_type = serializers.CharField(source="product_type.name", required=False)
    size_option = serializers.CharField(source="size_option.size", required=False)
    available_size_options = serializers.SerializerMethodField()
    available_color_options = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField(read_only=True)
    image_url = serializers.SerializerMethodField(read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "product_id",
            "product_type",
            "name",
            "description",
            "price",
            "discount",
            "discount_start",
            "discount_end",
            "discounted_price",
            "stock_quantity",
            "categories",
            "brand",
            "size_option",
            "available_size_options",
            "color_option",
            "available_color_options",
            "rating",
            "review_count",
            "reviews",
            "image_url",
            "images",
            "tags",
            "created_at",
            "updated_at",
        ]
        extra_kwargs = {
            "name": {"required": True},
            "description": {"required": True},
            "price": {"required": True},
            "stock_quantity": {"required": True},
            "discount": {"required": False},
            "discount_start": {"required": False},
            "discount_end": {"required": False},
            "available_size_options": {"required": False},  # Keep this
            "color_option": {"required": False},
        }

    def get_available_size_options(self, obj: Product) -> List[str]:
        """Return a list of size strings from available_size_options."""
        return [size_option.size for size_option in obj.available_size_options.all()]


    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_available_color_options(self, obj) -> List[str]:
        """Return the available color options."""
        return obj.available_color_options

    def get_discounted_price(self, obj: Product) -> Optional[float]:
        if obj.is_discount_active():
            return obj.discounted_price
        return obj.price

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_image_url(self, obj: Product) -> List[str]:
        cached_url = cache.get(f"product_image_url_{obj.pk}")
        if not cached_url:
            cached_url = obj.get_image_url()
            cache.set(f"product_image_url_{obj.pk}", cached_url, timeout=60 * 15)
        return cached_url

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_images(self, obj: Product) -> List[str]:
        return [image.image.url for image in obj.product_images.all()]


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class MenuSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = Menu
        fields = ["id", "title", "image_url", "categories"]
