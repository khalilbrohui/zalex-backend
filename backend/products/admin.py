from django.contrib import messages
from django.forms.models import inlineformset_factory
from django.utils.translation import gettext_lazy as _
from django.contrib import admin
from django import forms

from .models import Category, Menu, Product, ProductImage, Tag, SizeOption, ProductType
from .forms import ProductForm, ProductImageInlineFormSet

class CategoryInline(admin.TabularInline):
    model = Menu.categories.through
    extra = 1


class MenuAdmin(admin.ModelAdmin):
    inlines = [CategoryInline]
    list_display = ("title",)
    filter_horizontal = ("categories",)


class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)


class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)


admin.site.register(Tag, TagAdmin)


class ProductImageInline(admin.StackedInline):
    model = ProductImage
    extra = 1
    fields = ["image"]
    formset = ProductImageInlineFormSet

# Admin for ProductType
class ProductTypeAdmin(admin.ModelAdmin):
    list_display = ["name"]


# Admin for SizeOption
class SizeOptionAdmin(admin.ModelAdmin):
    list_display = ["size", "product_type"]
    list_filter = ["product_type"]
    search_fields = ["size", "product_type__name"]


class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "product_type",
        "description",
        "price",
        "stock_quantity",
        "discounted_price",
        # "discount_start",
        # "discount_end",
        "is_discount_active",
        "size_option",
        "get_available_size_options",
        "color_option",
        "get_available_color_options",
        "get_categories",
        "get_tags",
    )
    search_fields = ("name", "description")
    inlines = [ProductImageInline]
    form = ProductForm


    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter the size_option field based on the selected product_type."""
        if db_field.name == "size_option" and request._obj_ is not None:
            kwargs["queryset"] = SizeOption.objects.filter(product_type=request._obj_.product_type)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        """Filter available_size_options field based on the selected product_type."""
        if db_field.name == "available_size_options" and request._obj_ is not None:
            kwargs["queryset"] = SizeOption.objects.filter(product_type=request._obj_.product_type)
        return super().formfield_for_manytomany(db_field, request, **kwargs)

    def get_form(self, request, obj=None, **kwargs):
        """Store the object in request to access it in formfield_for_foreignkey."""
        request._obj_ = obj
        return super().get_form(request, obj, **kwargs)


    class Media:
        js = ("js/update_size_options.js",)

    # Tags display
    def get_tags(self, obj):
        return ", ".join([tag.name for tag in obj.tags.all()])

    get_tags.short_description = "Tags"

    def get_available_size_options(self, obj):
        """Display available size options based on the product type."""
        if obj.product_type:
            size_options = SizeOption.objects.filter(product_type=obj.product_type)
            if size_options.exists():
                return ", ".join([size.size for size in size_options])
            else:
                return "No size options available for this product type"
        return "No product type assigned"

    get_available_size_options.short_description = "Available Size Options"

    # Available color options display
    def get_available_color_options(self, obj):
        """Display available color options in a comma-separated list."""
        return ", ".join(obj.available_color_options)  # Get from the property

    get_available_color_options.short_description = "Available Color Options"

    # Categories display
    def get_categories(self, obj):
        return ", ".join([category.name for category in obj.categories.all()])

    get_categories.short_description = "Categories"

    # Discounted price display
    def discounted_price(self, obj):
        return obj.discounted_price

    discounted_price.short_description = "Discounted Price"

    # Discount active status display
    def is_discount_active(self, obj):
        return obj.is_discount_active()

    is_discount_active.boolean = True


class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "image")


admin.site.register(Menu, MenuAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(ProductType, ProductTypeAdmin)
admin.site.register(SizeOption, SizeOptionAdmin)
