from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.menus.views import MenuSearchView, VendorMenuItemViewSet, VendorMenuView

router = DefaultRouter()
router.register(r"vendor/menu-items", VendorMenuItemViewSet, basename="vendor-menu-item")

urlpatterns = [
    path("vendors/<slug:slug>/menu/", VendorMenuView.as_view(), name="vendor-menu"),
    path("menu/search/", MenuSearchView.as_view(), name="menu-search"),
    path("", include(router.urls)),
]
