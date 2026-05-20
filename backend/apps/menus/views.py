from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.core.permissions import IsVendorOrAdmin
from apps.menus.models import MenuCategory, MenuItem
from apps.menus.serializers import (
    MenuCategorySerializer,
    MenuItemSerializer,
    MenuItemWriteSerializer,
)
from apps.vendors.models import Vendor, VendorStatus


class VendorMenuView(generics.ListAPIView):
    """Public menu for an approved vendor."""
    serializer_class = MenuCategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None  # Return a plain array for frontends

    def get_queryset(self):
        vendor = get_object_or_404(
            Vendor, slug=self.kwargs["slug"], status=VendorStatus.APPROVED
        )
        return (
            MenuCategory.objects.filter(vendor=vendor, is_active=True)
            .prefetch_related("items")
        )


class MenuSearchView(generics.ListAPIView):
    serializer_class = MenuItemSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["vendor"]
    search_fields = ["name", "description"]

    def get_queryset(self):
        return MenuItem.objects.filter(
            is_available=True,
            vendor__status=VendorStatus.APPROVED,
        ).select_related("vendor")


class VendorMenuItemViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsVendorOrAdmin]

    def get_vendor(self):
        if self.request.user.role in ("owner_admin", "support_admin"):
            return get_object_or_404(Vendor, id=self.kwargs.get("vendor_id"))
        return self.request.user.vendor_profile

    def get_queryset(self):
        return MenuItem.objects.filter(vendor=self.get_vendor())

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return MenuItemWriteSerializer
        return MenuItemSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["vendor"] = self.get_vendor()
        return ctx
