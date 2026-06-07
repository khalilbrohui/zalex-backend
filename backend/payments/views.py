from django.conf import settings
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
import stripe
from paypalrestsdk import Payment as PayPalPayment

from .serializers import PaymentSerializer, StripePaymentIntentSerializer
from .models import Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripePaymentIntentView(GenericAPIView):
    serializer_class = StripePaymentIntentSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                amount = serializer.validated_data.get("amount")
                currency = serializer.validated_data.get("currency")

                # Create the payment intent
                intent = stripe.PaymentIntent.create(
                    amount=amount,
                    currency=currency,
                    payment_method_types=["card"],
                )
                
                return Response(
                    {"client_secret": intent["client_secret"]},
                    status=status.HTTP_200_OK,
                )

            except stripe.error.StripeError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PaymentView(APIView):
    serializer_class = PaymentSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            payment_method = serializer.validated_data.get("payment_method")
            amount = serializer.validated_data.get("amount")

            try:
                if payment_method == "stripe":
                    stripe_token = serializer.validated_data.get("stripe_token")
                    charge = stripe.Charge.create(
                        amount=int(
                            float(amount) * 100
                        ),  # Stripe expects amount in cents
                        currency="usd",
                        source=stripe_token,
                        description="Payment for your order",
                    )

                    payment = Payment.objects.create(
                        user=request.user,
                        stripe_charge_id=charge["id"],
                        amount=amount,
                        payment_method="stripe",
                    )

                elif payment_method == "paypal":
                    paypal_order_id = serializer.validated_data.get("paypal_order_id")
                    # Assuming you've already created the PayPal payment and captured the ID
                    paypal_payment = PayPalPayment.find(paypal_order_id)
                    if paypal_payment.state == "approved":
                        payment = Payment.objects.create(
                            user=request.user,
                            paypal_order_id=paypal_order_id,
                            amount=amount,
                            payment_method="paypal",
                        )
                    else:
                        return Response(
                            {"error": "PayPal payment not approved"},
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                return Response(
                    {"status": "Payment successful"}, status=status.HTTP_200_OK
                )
            except (stripe.error.StripeError, Exception) as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
