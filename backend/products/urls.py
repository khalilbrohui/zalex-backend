from django.urls import path

from . import views
from .views import (
    ProductsByMenuView,
    MenuListView,
    # FlashSaleProductsView,
    NewProductsView,
    MenuDetailView,
    ProductsByCategoryView,
    RelatedProductListView,
    HotDealsView,
    PopularSalesView,
    DiscountedProductsView,
)

urlpatterns = [
    path("", views.product_list_view, name="product-list"),
    path("<int:pk>/", views.product_detail_view, name="product-detail"),
    path(
        "<int:product_id>/related/",
        RelatedProductListView.as_view(),
        name="related-products-list",
    ),
    # path("<int:pk>/update", views.product_update_view, name="product-edit"),
    # path("<int:pk>/delete", views.product_delete_view),
    path(
        "discounted-products/",
        DiscountedProductsView.as_view(),
        name="discounted-products",
    ),
    path("hot-deals/", HotDealsView.as_view(), name="hot-deals"),
    path("popular-sales/", PopularSalesView.as_view(), name="popular-sales"),
    path("menus/", MenuListView.as_view(), name="menu-list"),
    path("<int:menu_id>/", ProductsByMenuView.as_view(), name="products-by-menu"),
    path("category/", ProductsByCategoryView.as_view(), name="products_category"),
    # path("flash-sales/", FlashSaleProductsView.as_view(), name="flash-sale-products"),
    path("new/", NewProductsView.as_view(), name="new"),
    path("menus/<int:id>/", MenuDetailView.as_view(), name="menu-detail"),
]
