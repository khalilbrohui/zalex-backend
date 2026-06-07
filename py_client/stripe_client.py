import os
import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

response = stripe.PaymentIntent.create(
    amount=200,
    currency="usd",
    automatic_payment_methods={"enabled": True},
)

print(response)