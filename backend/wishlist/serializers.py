from rest_framework import serializers
from .models import Wishlist, WishlistItem


class BulkWishlistItemSerializer(serializers.Serializer):
    product = serializers.IntegerField()


class BulkWishlistSerializer(serializers.Serializer):
    items = BulkWishlistItemSerializer(many=True)


class WishlistItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = WishlistItem
        fields = ["id", "product", "product_name", "product_price", "added_at"]


class WishlistSerializer(serializers.ModelSerializer):
    wishlist_items = WishlistItemSerializer(many=True, read_only=True)

    class Meta:
        model = Wishlist
        fields = ["id", "user", "wishlist_items", "created_at"]
