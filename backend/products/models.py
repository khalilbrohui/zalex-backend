from datetime import timedelta
from typing import Optional
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import F, DecimalField, Case, When
from django.db.models import Q
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True, db_index=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Menu(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    image_url = models.ImageField(upload_to="menu_images/")
    categories = models.ManyToManyField(Category, related_name="menus")

    def __str__(self):
        return self.title


class ProductQuerySet(models.QuerySet):
    def search(self, query, user=None):
        lookup = Q(title__icontains=query) | Q(content__icontains=query)
        qs = self.is_public().filter(lookup)
        if user is not None:
            qs2 = self.filter(user=user).filter(lookup)
            qs = (qs | qs2).distinct()
        return qs

    def by_menu(self, menu_id):
        menu = Menu.objects.get(id=menu_id)
        categories = menu.categories.all()
        return self.filter(categories__in=categories).distinct()

    def new_products(self):
        thirty_days_ago = timezone.now() - timedelta(days=30)
        return self.filter(created_at__gte=thirty_days_ago)

    def with_related_data(self):
        return (
            self.prefetch_related("categories", "product_images", "reviews")
            .select_related("flash_sales")
            .annotate(
                flash_sale_price=Case(
                    When(
                        flash_sales__start_time__lte=timezone.now(),
                        flash_sales__end_time__gte=timezone.now(),
                        flash_sales__discount_percentage__gt=0,
                        then=F("price")
                        - (F("price") * F("flash_sales__discount_percentage") / 100),
                    ),
                    default=F("price"),
                    output_field=DecimalField(),
                )
            )
        )


class ProductManager(models.Manager):
    def get_queryset(self):
        return ProductQuerySet(self.model, using=self._db)

    def search(self, query, user=None):
        return self.get_queryset().search(query=query, user=user)

    def new_products(self):
        return self.get_queryset().new_products()

    def all_products(self):
        return self.get_queryset().with_related_data()


class Tag(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


# ProductType model
class ProductType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


# SizeOption model linked to ProductType
class SizeOption(models.Model):
    size = models.CharField(max_length=20)
    product_type = models.ForeignKey(
        ProductType, related_name="size_options", on_delete=models.CASCADE
    )

    def __str__(self):
        return f"{self.size}"


class Product(models.Model):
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

    # SIZE_OPTIONS = {
    #     "clothing": [
    #         ("S", "S"),
    #         ("M", "M"),
    #         ("L", "L"),
    #         ("XL", "XL"),
    #         ("XXL", "XXL"),
    #         ("One Size", "One Size"),
    #         ("Adjustable", "Adjustable"),
    #     ],
    #     "bag": [
    #         ("Mini", "Mini"),
    #         ("Small", "Small"),
    #         ("Medium", "Medium"),
    #         ("Large", "Large"),
    #         ("Oversized", "Oversized"),
    #     ],
    #     "accessory": [("One Size", "One Size")],
    #     "jewelry": [
    #         ("5", "5"),
    #         ("6", "6"),
    #         ("7", "7"),
    #         ("8", "8"),
    #         ("9", "9"),
    #         ("10", "10"),
    #         ("11", "11"),
    #         ("12", "12"),
    #     ],
    # }

    product_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    product_type = models.ForeignKey(
        ProductType, on_delete=models.CASCADE, null=True, blank=True
    )
    discount = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    tags = models.ManyToManyField("Tag", related_name="products_with_tags", blank=True)
    discount_start = models.DateTimeField(null=True, blank=True)
    discount_end = models.DateTimeField(null=True, blank=True)
    stock_quantity = models.IntegerField()
    categories = models.ManyToManyField("Category", related_name="products")
    brand = models.CharField(max_length=255, blank=False, null=False)

    # Associate size options with the product
    size_option = models.ForeignKey(
        SizeOption, on_delete=models.SET_NULL, null=True, blank=True
    )

    # List of available sizes for the product
    available_size_options = models.ManyToManyField(
        SizeOption, related_name="products_with_size_options", blank=True
    )

    # Single selected color for a product
    color_option = models.CharField(
        max_length=50, choices=COLOR_OPTIONS, blank=True, null=True
    )
    rating = models.DecimalField(max_digits=3, decimal_places=1, blank=True, null=True)
    review_count = models.IntegerField(default=0)
    sales_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    # def clean(self):
    #     """Validate size_option based on product_type."""
    #     if self.size_option and self.product_type:
    #         if self.size_option.product_type != self.product_type:
    #             raise ValidationError(
    #                 f"The selected size '{self.size_option.size}' does not match the product type '{self.product_type.name}'."
    #             )
    #     super().clean()

    def update_tags(self):
        """Dynamically updates tags based on stock and discount."""
        self.tags.clear()

        if self.stock_quantity < 10:
            low_stock_tag, created = Tag.objects.get_or_create(
                name="Low Stock", description="This product is low on stock."
            )
            self.tags.add(low_stock_tag)

        if self.discount > 0:
            discounted_tag, created = Tag.objects.get_or_create(
                name="On Sale", description="This product is currently on sale."
            )
            self.tags.add(discounted_tag)

    def __str__(self):
        return self.name

    @property
    def available_color_options(self):
        """Return the list of predefined color options."""
        return [color[0] for color in self.COLOR_OPTIONS]

    @property
    def discounted_price(self):
        """Calculates the discounted price."""
        if self.discount and self.discount > 0:
            return self.price - (self.price * (self.discount / 100))
        return self.price

    def is_discount_active(self):
        """Checks if the discount is currently active."""
        now = timezone.now()
        if self.discount and self.discount_start and self.discount_end:
            return self.discount_start <= now <= self.discount_end
        return False

    def get_image_url(self) -> Optional[str]:
        """Returns the URL of the first product image."""
        first_image = self.product_images.first()
        return first_image.image.url if first_image else None

    def get_discounted_price(self):
        """Returns the discounted price if the discount is active."""
        if self.is_discount_active():
            return self.price * (1 - self.discount / 100)
        return self.price

    def get_image_url(self) -> Optional[str]:
        """Returns the URL of the first product image."""
        first_image = self.product_images.first()
        return first_image.image.url if first_image else None

    objects = ProductManager()


class ProductImage(models.Model):
    image_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        "products.Product", on_delete=models.CASCADE, related_name="product_images"
    )
    image = models.ImageField(
        upload_to="product_images/",
        blank=False,
        null=False,
    )  # Each additional image URL
    def clean(self):
        # Ensure that an image is provided when creating or updating a ProductImage.
        if not self.image:
            raise ValidationError("Image is required for each product image.")
        
        # If you want to check if the Product exists or is saved, add that condition here.
        if not self.product:
            raise ValidationError("Product must be associated with an image.")
        
        super().clean()  # Call the parent class clean method to ensure other checks are also run.
    
    def save(self, *args, **kwargs):
        self.full_clean()  # Ensure validation is triggered when saving
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} Image"
