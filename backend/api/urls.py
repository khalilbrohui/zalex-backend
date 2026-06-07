from django.urls import path, include

from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from .views import SendEmailView
from accounts.views import UserDetailView, UserListView, EmailUpdateView

urlpatterns = [
    # User profiles
    path("users/", UserListView.as_view(), name="user-list"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
    path('users/update-email/', EmailUpdateView.as_view(), name='update-email'),
    # Authentication
    path("auth/", include("authentication.urls")),
    path("search/", include("search.urls")),
    path("products/", include("products.urls")),
    path("payments/", include("payments.urls")),
    path("orders/", include("orders.urls")),
    path("shipping/", include("shipping.urls")),
    path("wishlist/", include("wishlist.urls")),
    path("reviews/", include("reviews.urls")),
    path("cart/", include("cart.urls")),
    # Sending email
    path('send-email/', SendEmailView.as_view(), name='send-email'),
    # path("v2/", include("cfehome.routers")),
    # Schema and documentation
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "swagger/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"
    ),
]
