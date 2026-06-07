from algoliasearch_django import AlgoliaIndex
from algoliasearch_django.decorators import register
from .models import Product


@register(Product)
class ProductIndex(AlgoliaIndex):
    fields = [
        "name",
        "description",
        "price",
        "categories",
        "created_at",
    ]
    settings = {"searchableAttributes": ["name", "description"]}
