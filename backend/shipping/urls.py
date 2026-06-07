from django.urls import path
from . import views

urlpatterns = [
    path('', views.ShippingAddressCreateListView.as_view(), name='shipping-list-create'),
    path('<int:user_id>/', views.ShippingAddressRetrieveUpdateView.as_view(), name='shipping-detail'),
    path('deliveries', views.DeliveryListView.as_view(), name='delivery-list'),
]
