from django import forms
from django.forms import BaseInlineFormSet
from django.core.exceptions import ValidationError

from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"

    def clean_available_size_options(self):
        available_size_options = self.cleaned_data.get("available_size_options")
        if not available_size_options:
            raise forms.ValidationError(
                "At least one available size option must be provided."
            )
        return available_size_options
    def clean_size_option(self):
        size_option = self.cleaned_data.get("size_option")
        if size_option is None:
            raise forms.ValidationError("A size option must be selected for the product.")
        return size_option

    def clean_color_option(self):
        color_option = self.cleaned_data.get("color_option")
        if color_option is None:
            raise forms.ValidationError("A color option must be selected for the product.")
        return color_option
    
    def clean(self):
        cleaned_data = super().clean()
        size_option = cleaned_data.get("size_option")
        product_type = cleaned_data.get("product_type")

        # Validate size_option based on product_type
        if size_option and product_type:
            if size_option.product_type != product_type:
                raise forms.ValidationError(
                    f"The selected size '{size_option.size}' does not match the product type '{product_type.name}'."
                )

        return cleaned_data
class ProductImageInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        
        # Check if at least one valid image is provided
        has_image = any(
            form.cleaned_data.get('image') and not form.cleaned_data.get('DELETE')
            for form in self.forms
            if not form.cleaned_data.get('DELETE', False)  # Ignore deleted forms
        )
        
        if not has_image:
            raise ValidationError("At least one image is required for the product.")