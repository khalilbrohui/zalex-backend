from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UserProfile

# class CustomUserAdmin(UserAdmin):
#     model = CustomUser
#     list_display = ('email', 'username', 'is_verified', 'is_staff', 'is_active',)
#     list_filter = ('is_verified', 'is_staff', 'is_active',)
#     fieldsets = (
#         (None, {'fields': ('email', 'username', 'password', 'is_verified')}),
#         ('Permissions', {'fields': ('is_staff', 'is_active')}),
#     )
#     add_fieldsets = (
#         (None, {
#             'classes': ('wide',),
#             'fields': ('email', 'username', 'password1', 'password2', 'is_verified', 'is_staff', 'is_active')}
#         ),
#     )
#     search_fields = ('email', 'username',)
#     ordering = ('email',)

# admin.site.register(CustomUser, CustomUserAdmin)
# admin.site.register(UserProfile)


class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = (
        "email",
        "username",
        "is_verified",
        "is_staff",
        "is_active",
    )
    list_filter = (
        "is_verified",
        "is_staff",
        "is_active",
    )
    actions = ["mark_as_verified"]  # Add a custom action

    def mark_as_verified(self, request, queryset):
        queryset.update(is_verified=True)
        self.message_user(request, "Selected users have been marked as verified.")

    mark_as_verified.short_description = "Mark selected users as verified"

    fieldsets = (
        (None, {"fields": ("email", "username", "password", "is_verified")}),
        ("Permissions", {"fields": ("is_staff", "is_active")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "username",
                    "password1",
                    "password2",
                    "is_verified",
                    "is_staff",
                    "is_active",
                ),
            },
        ),
    )
    search_fields = (
        "email",
        "username",
    )
    ordering = ("email",)


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(UserProfile)
