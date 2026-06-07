from django.urls import path
from .views import (
    CartDetailView,
    AddToCartView,
    RemoveFromCartView,
    UpdateCartView,
    ClearCartView,
    BulkAddToCartView,
)

urlpatterns = [
    path("", CartDetailView.as_view(), name="cart-detail"),
    path("add/", AddToCartView.as_view(), name="add-to-cart"),
    path("bulk-add/", BulkAddToCartView.as_view(), name="bulk-add-to-cart"),
    path(
        "remove/<int:product_id>/",
        RemoveFromCartView.as_view(),
        name="remove-from-cart",
    ),
    path("update/", UpdateCartView.as_view(), name="update-cart"),
    path("clear/", ClearCartView.as_view(), name="clear-cart"),
]
