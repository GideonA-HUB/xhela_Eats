from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.vendors.views import (
    AdminVendorViewSet,
    PublicVendorViewSet,
    VendorCategoryViewSet,
    VendorOnboardingView,
    VendorProfileView,
)

router = DefaultRouter()
router.register(r"vendor-categories", VendorCategoryViewSet, basename="vendor-category")
router.register(r"vendors", PublicVendorViewSet, basename="vendor")
router.register(r"admin/vendors", AdminVendorViewSet, basename="admin-vendor")

urlpatterns = [
    path("vendor/profile/", VendorProfileView.as_view(), name="vendor-profile"),
    path("vendor/onboarding/", VendorOnboardingView.as_view(), name="vendor-onboarding"),
    path("", include(router.urls)),
]
