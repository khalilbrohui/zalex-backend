from django.urls import path
from .views import PaymentView, StripePaymentIntentView

urlpatterns = [
    path("create-payment/", PaymentView.as_view(), name="create-payment"),
    path(
        "create-payment-intent/",
        StripePaymentIntentView.as_view(),
        name="create-payment-intent",
    ),
]
