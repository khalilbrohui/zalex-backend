from celery import shared_task
from celery.schedules import crontab
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import Product


@receiver(pre_save, sender=Product)
def reset_expired_discount(sender, instance, **kwargs):
    """Reset discount if the discount period has expired."""
    # Check if the instance already exists
    if instance.pk:
        # Fetch the current state of the product from the database
        current_product = Product.objects.get(pk=instance.pk)
        # Compare the existing discount end time with the current time
        if (
            current_product.discount_end
            and timezone.now() > current_product.discount_end
        ):
            instance.discount = 0
            instance.discount_start = None
            instance.discount_end = None


@shared_task
def reset_expired_discounts():
    now = timezone.now()
    expired_products = Product.objects.filter(discount_end__lt=now)
    for product in expired_products:
        product.discount = 0
        product.discount_start = None
        product.discount_end = None
        product.save()


@receiver(post_save, sender=Product)
def update_product_tags(sender, instance, created, **kwargs):
    if created:
        # Update tags for new products
        instance.update_tags()
    else:
        # Update tags for existing products if needed
        instance.update_tags()


# In your celery.py or similar configuration file
from celery import Celery

app = Celery("cfehome")

app.conf.beat_schedule = {
    "reset-expired-discounts-every-day": {
        "task": "cfehome.tasks.reset_expired_discounts",
        "schedule": crontab(hour=0, minute=0),  # Runs every day at midnight
    },
}
