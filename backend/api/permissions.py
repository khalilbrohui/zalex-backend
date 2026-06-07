from rest_framework import permissions


class IsStaffEditorPermission(permissions.DjangoModelPermissions):
    perms_map = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
        "HEAD": [],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }

    # def has_permission(self, request, view):
    #     if not request.user.is_staff:
    #         return False
    #     return super().has_permission(request, view)


class IsUserEditorPermission(permissions.BasePermission):
    """
    Custom permission to allow authenticated users to perform a custom CRUD operation.
    """

    def has_permission(self, request, view):
        # Custom permission check at the request level (before accessing a specific object).
        # Allow access if the request method is "CUSTOM_METHOD" and the user is authenticated.
        if request.method in ["CUSTOM_METHOD"]:
            return request.user.is_authenticated
        # Default to allowing access for all other methods if no restriction applies.
        return True

    def has_object_permission(self, request, view, obj):
        # Custom permission check at the object level.
        # Allow access if the request method is "CUSTOM_METHOD" and the user is the owner of the object.
        if request.method == "CUSTOM_METHOD":
            return request.user == obj.owner
        # Default to allowing access for all other methods if no restriction applies.
        return True
