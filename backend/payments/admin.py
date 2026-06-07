from django.contrib import admin
from .models import Payment


class PaymentAdmin(admin.ModelAdmin):
    list_display = ("user", "stripe_charge_id", "amount", "timestamp")
    search_fields = ("stripe_charge_id", "user__username")
    list_filter = ("timestamp", "user")
    readonly_fields = ("stripe_charge_id", "amount", "timestamp")

    def has_add_permission(self, request):
        # Optionally disable the add permission if you don't want to manually add payments
        return False

    def has_change_permission(self, request, obj=None):
        # Optionally disable change permissions for payments
        return True

    def has_delete_permission(self, request, obj=None):
        # Optionally disable delete permissions for payments
        return False


admin.site.register(Payment, PaymentAdmin)
