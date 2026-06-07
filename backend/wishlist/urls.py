from django.urls import path
from .views import (
    WishlistDetailView,
    WishlistItemCreateView,
    WishlistItemDeleteView,
    ClearWishlistView,
    BulkWishlistItemCreateView,
)

urlpatterns = [
    path("", WishlistDetailView.as_view(), name="wishlist-detail"),
    path("add/", WishlistItemCreateView.as_view(), name="wishlist-item-create"),
    path(
        "bulk-add/",
        BulkWishlistItemCreateView.as_view(),
        name="bulk-add-wishlist",
    ),
    path(
        "remove/<int:pk>/",
        WishlistItemDeleteView.as_view(),
        name="wishlist-item-delete",
    ),
    path("clear/", ClearWishlistView.as_view(), name="clear-wishlist"),
]
