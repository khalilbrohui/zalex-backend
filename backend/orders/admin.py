from django.contrib import admin

from shipping.models import ShippingAddress
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "order_date",
        "status",
        "total_amount",
    )
    search_fields = (
        "user__username",
        "status",
    )
    list_filter = ("status", "order_date")
    inlines = [OrderItemInline]


admin.site.register(Order, OrderAdmin)
