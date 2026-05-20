from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from apps.accounts.models import Address, CustomerProfile, User, VerificationCode


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("phone", "email", "role", "is_verified", "is_active", "created_at")
    list_filter = ("role", "is_verified", "is_active", "is_staff")
    search_fields = ("phone", "email", "first_name", "last_name")
    ordering = ("-created_at",)
    fieldsets = (
        (None, {"fields": ("phone", "password")}),
        ("Personal", {"fields": ("email", "first_name", "last_name", "avatar_url")}),
        ("Role & Status", {"fields": ("role", "is_verified", "email_verified", "phone_verified")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("phone", "email", "password1", "password2", "role", "is_staff"),
            },
        ),
    )


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "referral_code", "created_at")
    search_fields = ("user__phone", "referral_code")


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("user", "label", "area", "city", "is_default")
    list_filter = ("city", "is_default")
    search_fields = ("user__phone", "street", "area")


@admin.register(VerificationCode)
class VerificationCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code_type", "code", "is_used", "expires_at")
    list_filter = ("code_type", "is_used")
