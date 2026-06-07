from rest_framework import serializers
from .models import Payment


class StripePaymentIntentSerializer(serializers.Serializer):
    amount = serializers.IntegerField()  # In cents
    currency = serializers.CharField(max_length=3, default="usd")


class PaymentSerializer(serializers.ModelSerializer):
    stripe_token = serializers.CharField(write_only=True, required=False)
    paypal_order_id = serializers.CharField(write_only=True, required=False)
    payment_method = serializers.ChoiceField(choices=Payment.PAYMENT_METHOD_CHOICES)

    class Meta:
        model = Payment
        fields = ["stripe_token", "paypal_order_id", "amount", "payment_method"]

    def create(self, validated_data):
        payment_method = validated_data["payment_method"]
        stripe_token = validated_data.get("stripe_token", None)
        paypal_order_id = validated_data.get("paypal_order_id", None)

        if payment_method == "stripe" and not stripe_token:
            raise serializers.ValidationError(
                "Stripe token is required for Stripe payment."
            )
        if payment_method == "paypal" and not paypal_order_id:
            raise serializers.ValidationError(
                "PayPal order ID is required for PayPal payment."
            )

        payment = Payment.objects.create(**validated_data)
        return payment
