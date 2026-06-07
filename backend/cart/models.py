from decimal import Decimal
from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.db import models
from typing import Union

from products.models import Product, SizeOption, Tag


class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart of {self.user.username}"

    def total_price(self) -> Union[float, Decimal]:
        return sum(item.get_total_price() for item in self.items.all())

    def item_count(self):
        return self.items.count()


class CartItem(models.Model):
    COLOR_OPTIONS = [
        ("Red", "Red"),
        ("Blue", "Blue"),
        ("Green", "Green"),
        ("Black", "Black"),
        ("White", "White"),
        ("Yellow", "Yellow"),
        ("Purple", "Purple"),
        ("Gray", "Gray"),
    ]
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    size_option = models.ForeignKey(
        SizeOption, on_delete=models.SET_NULL, null=True, blank=True
    )
    available_size_options = models.ManyToManyField(
        SizeOption, related_name="cart_item_with_size_options", blank=True
    )
    color_option = models.CharField(
        max_length=50, choices=COLOR_OPTIONS, blank=True, null=True
    )
    tags = models.ManyToManyField(Tag, related_name="cart_item_with_tags", blank=True)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def available_color_options(self):
        """Return the list of predefined color options."""
        return [color[0] for color in self.COLOR_OPTIONS]

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def get_total_price(self):
        # Get the discounted price (if applicable)
        discounted_price = self.product.get_discounted_price()
        # Use the discounted price if it's lower than the regular price
        price_to_use = discounted_price if discounted_price < self.price else self.price
        return price_to_use * Decimal(self.quantity)
