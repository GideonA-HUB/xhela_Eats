from rest_framework.permissions import BasePermission


class IsRole(BasePermission):
    """Allow access only if user has one of the allowed roles."""

    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in self.allowed_roles


class IsCustomer(IsRole):
    allowed_roles = ("customer",)


class IsVendor(IsRole):
    allowed_roles = ("vendor",)


class IsRider(IsRole):
    allowed_roles = ("rider",)


class IsOwnerAdmin(IsRole):
    allowed_roles = ("owner_admin",)


class IsSupportAdmin(IsRole):
    allowed_roles = ("support_admin",)


class IsAdminUser(IsRole):
    allowed_roles = ("owner_admin", "support_admin")


class IsVendorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in ("vendor", "owner_admin", "support_admin")
