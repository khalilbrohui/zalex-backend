from django.contrib import admin
from .models import ShippingAddress, Delivery


class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "address",
        "city",
        "state",
        "country",
        "postal_code",
        "created_at",
    )
    search_fields = (
        "user__username",
        "address",
        "city",
        "state",
        "country",
        "postal_code",
    )
    list_filter = ("country", "state", "city")


class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("order", "status", "delivery_date", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("order__order_id", "status")


admin.site.register(Delivery, DeliveryAdmin)
admin.site.register(ShippingAddress, ShippingAddressAdmin)
