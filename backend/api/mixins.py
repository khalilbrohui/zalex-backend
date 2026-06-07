from rest_framework import permissions

from .permissions import IsStaffEditorPermission, IsUserEditorPermission


class StaffEditorPermissionMixin:
    permission_classes = [permissions.IsAdminUser, IsStaffEditorPermission]


class UserEditorPermissionMixin:
    permission_classes = [IsUserEditorPermission]
