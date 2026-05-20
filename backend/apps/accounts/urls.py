from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.views import (
    AddressDetailView,
    AddressListCreateView,
    MeView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    PhoneTokenObtainPairView,
    RegisterCustomerView,
    RegisterRiderView,
    RegisterVendorView,
    RequestVerificationView,
    VerifyCodeView,
)

urlpatterns = [
    path("auth/register/customer/", RegisterCustomerView.as_view(), name="register-customer"),
    path("auth/register/vendor/", RegisterVendorView.as_view(), name="register-vendor"),
    path("auth/register/rider/", RegisterRiderView.as_view(), name="register-rider"),
    path("auth/login/", PhoneTokenObtainPairView.as_view(), name="token-obtain"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("auth/verify/", VerifyCodeView.as_view(), name="verify-code"),
    path("auth/verify/request/", RequestVerificationView.as_view(), name="request-verify"),
    path("auth/password/reset/", PasswordResetRequestView.as_view(), name="password-reset"),
    path(
        "auth/password/reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
    path("auth/me/", MeView.as_view(), name="me"),
    path("addresses/", AddressListCreateView.as_view(), name="address-list"),
    path("addresses/<uuid:pk>/", AddressDetailView.as_view(), name="address-detail"),
]
