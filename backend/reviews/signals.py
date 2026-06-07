from django.db import models
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Review


@receiver(post_save, sender=Review)
def update_product_rating_and_review_count_on_save(sender, instance, **kwargs):
    update_product_rating_and_review_count(sender, instance, **kwargs)


@receiver(post_delete, sender=Review)
def update_product_rating_and_review_count_on_delete(sender, instance, **kwargs):
    update_product_rating_and_review_count(sender, instance, **kwargs)


def update_product_rating_and_review_count(sender, instance, **kwargs):
    product = instance.product

    review_data = Review.objects.filter(product=product).aggregate(
        review_count=models.Count("product_id"), average_rating=models.Avg("rating")
    )

    product.review_count = review_data["review_count"]
    product.rating = review_data["average_rating"]

    product.save()
