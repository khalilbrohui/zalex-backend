from rest_framework import generics, mixins
from rest_framework.response import Response

from .models import ShippingAddress, Delivery
from .serializers import ShippingAddressSerializer, DeliverySerializer


class ShippingAddressCreateListView(generics.ListCreateAPIView):
    queryset = ShippingAddress.objects.all()
    serializer_class = ShippingAddressSerializer


class ShippingAddressRetrieveUpdateView(
    generics.GenericAPIView, mixins.RetrieveModelMixin, mixins.UpdateModelMixin
):
    queryset = ShippingAddress.objects.all()
    serializer_class = ShippingAddressSerializer
    lookup_field = "user_id"

    def get_queryset(self):
        return ShippingAddress.objects.filter(user=self.request.user)

    def get_object(self):
        user_id = self.kwargs.get("user_id")
        return ShippingAddress.objects.filter(user=user_id).first()

    def get(self, request, *args, **kwargs):
        shipping_address = self.get_object()
        if shipping_address:
            serializer = self.get_serializer(shipping_address)
            return Response(serializer.data)
        return Response(
            {"detail": "Shipping address not found for this user."}, status=404
        )

    def patch(self, request, *args, **kwargs):
        shipping_address = self.get_object()
        if not shipping_address:
            return Response({"detail": "Shipping address not found."}, status=404)

        serializer = self.get_serializer(
            shipping_address, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def put(self, request, *args, **kwargs):
        return self.patch(request, *args, **kwargs)


class DeliveryListView(generics.ListAPIView):
    queryset = Delivery.objects.all()
    serializer_class = DeliverySerializer

    def get_queryset(self):
        return Delivery.objects.filter(order__user=self.request.user)
