from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.core.permissions import IsAdminUser, IsVendor, IsVendorOrAdmin
from apps.vendors.models import Vendor, VendorCategory, VendorStatus
from apps.vendors.serializers import (
    VendorAdminSerializer,
    VendorDetailSerializer,
    VendorListSerializer,
    VendorOnboardingSerializer,
    VendorCategorySerializer,
)


class VendorCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VendorCategory.objects.filter(is_active=True)
    serializer_class = VendorCategorySerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"


class PublicVendorViewSet(viewsets.ReadOnlyModelViewSet):
    """Customer-facing approved vendors."""
    serializer_class = VendorListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["category", "area", "is_sponsored"]
    search_fields = ["name", "description", "area"]
    lookup_field = "slug"

    def get_queryset(self):
        return Vendor.objects.filter(status=VendorStatus.APPROVED).select_related("category")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return VendorDetailSerializer
        return VendorListSerializer


class VendorProfileView(generics.RetrieveUpdateAPIView):
    """Vendor's own business profile."""
    serializer_class = VendorOnboardingSerializer
    permission_classes = [IsAuthenticated, IsVendor]

    def get_object(self):
        return Vendor.objects.get(owner=self.request.user)


class VendorOnboardingView(generics.CreateAPIView):
    serializer_class = VendorOnboardingSerializer
    permission_classes = [IsAuthenticated, IsVendor]

    def create(self, request, *args, **kwargs):
        if hasattr(request.user, "vendor_profile"):
            return Response(
                {"detail": "Vendor profile already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().create(request, *args, **kwargs)


class AdminVendorViewSet(viewsets.ModelViewSet):
    queryset = Vendor.objects.select_related("owner", "category").all()
    serializer_class = VendorAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status", "area"]
    search_fields = ["name", "phone", "owner__phone"]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        vendor = self.get_object()
        vendor.status = VendorStatus.APPROVED
        vendor.approved_at = timezone.now()
        vendor.approved_by = request.user
        vendor.save(update_fields=["status", "approved_at", "approved_by", "updated_at"])
        return Response({"message": f"{vendor.name} approved."})

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        vendor = self.get_object()
        vendor.status = VendorStatus.SUSPENDED
        vendor.save(update_fields=["status", "updated_at"])
        return Response({"message": f"{vendor.name} suspended."})
