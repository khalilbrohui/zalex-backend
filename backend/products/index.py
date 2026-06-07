from algoliasearch_django import AlgoliaIndex
from algoliasearch_django.decorators import register
from django import forms

from .models import Product
from .serializers import ProductSerializer


def serialize_product_for_algolia(product):
    serializer = ProductSerializer(product)
    data = serializer.data
    data.pop("related_products", None)
    return data


# @register(Product)
# class ProductIndex(AlgoliaIndex):
# fields = [
#     "name",
#     "price",
#     # "image_url",
#     "description",
#     "stock_quantity",
#     "categories",
#     # "related_products",
# ]
# settings = {
#     "searchableAttributes": ["name", "description"],
#     # "attributesForFaceting": ["user", "public"],
# }
# categories = "get_categories"
@register(Product)
class ProductIndex(AlgoliaIndex):

    def get_object_id(self, obj):
        return obj.product_id

    def prepare(self, obj):
        # Prepare data using the customized serializer
        data = serialize_product_for_algolia(obj)
        return data


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initially set all size options to an empty list
        self.fields["size_options"].choices = []

        # Dynamically update the choices based on the product type
        if "product_type" in self.data:
            product_type = self.data.get("product_type")
        elif self.instance.pk:
            product_type = self.instance.product_type
        else:
            product_type = None

        if product_type == "clothing":
            self.fields["size_options"].choices = [
                ("S", "S"),
                ("M", "M"),
                ("L", "L"),
                ("XL", "XL"),
                ("XXL", "XXL"),
            ]
        elif product_type == "bag":
            self.fields["size_options"].choices = [
                ("Mini", "Mini"),
                ("Small", "Small"),
                ("Medium", "Medium"),
                ("Large", "Large"),
                ("Oversized", "Oversized"),
            ]
        elif product_type == "accessory":
            self.fields["size_options"].choices = [("One Size", "One Size")]
        elif product_type == "jewelry":
            self.fields["size_options"].choices = [
                ("5", "Size 5"),
                ("6", "Size 6"),
                ("7", "Size 7"),
                ("8", "Size 8"),
                ("9", "Size 9"),
                ("10", "Size 10"),
                ("11", "Size 11"),
                ("12", "Size 12"),
            ]
