from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response

from .models import Wishlist, WishlistItem
from .serializers import WishlistSerializer, WishlistItemSerializer, BulkWishlistSerializer
from products.models import Product


class BulkWishlistItemCreateView(generics.CreateAPIView):
    serializer_class = BulkWishlistSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        items = serializer.validated_data['items']
        response_data = {"added": [], "errors": []}

        for item in items:
            product_id = item["product"]
            
            try:
                product = Product.objects.get(product_id=product_id)

                wishlist_item, created = WishlistItem.objects.get_or_create(
                    wishlist=wishlist,
                    product=product,
                )

                if created:
                    response_data["added"].append({
                        "product_id": product_id,
                        "status": "added"
                    })
                else:
                    response_data["errors"].append({
                        "product_id": product_id,
                        "detail": "This product is already in your wishlist."
                    })
            except Product.DoesNotExist:
                response_data["errors"].append({
                    "product_id": product_id,
                    "detail": "Product not found."
                })

        return Response(WishlistItemSerializer(wishlist_item).data, status=status.HTTP_200_OK)

class WishlistDetailView(generics.RetrieveAPIView):
    queryset = Wishlist.objects.all()
    serializer_class = WishlistSerializer

    def get_object(self):
        wishlist, created = Wishlist.objects.get_or_create(user=self.request.user)
        return wishlist


class WishlistItemCreateView(generics.CreateAPIView):
    serializer_class = WishlistItemSerializer

    def create(self, request, *args, **kwargs):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        product_id = request.data.get("product")
        product = Product.objects.get(product_id=product_id)

        wishlist_item, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product,
        )

        if created:
            return Response(
                WishlistItemSerializer(wishlist_item).data,
                status=status.HTTP_201_CREATED,
            )
        else:
            return Response(
                {"detail": "This product is already in your wishlist."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class WishlistItemDeleteView(generics.DestroyAPIView):
    serializer_class = WishlistItemSerializer

    def get_queryset(self):
        wishlist, created = Wishlist.objects.get_or_create(user=self.request.user)
        return wishlist.wishlist_items.all()

    def get_object(self):
        # Get product_id from URL kwargs
        product_id = self.kwargs.get("pk")
        wishlist = Wishlist.objects.get(user=self.request.user)

        # Retrieve the WishlistItem based on the product_id
        wishlist_item = get_object_or_404(
            WishlistItem, wishlist=wishlist, product_id=product_id
        )
        return wishlist_item

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)



class ClearWishlistView(generics.DestroyAPIView):
    serializer_class = None

    def get_queryset(self):
        return WishlistItem.objects.filter(wishlist__user=self.request.user)

    def delete(self, request, *args, **kwargs):
        cart_items = self.get_queryset()
        cart_items.delete()
        return Response(
            {"detail": "All cart items have been deleted."},
            status=status.HTTP_204_NO_CONTENT,
        )

    def get_serializer(self, *args, **kwargs):
        return None
