from django.contrib import admin

from apps.menus.models import MenuCategory, MenuItem


class MenuItemInline(admin.TabularInline):
    model = MenuItem
    extra = 0


@admin.register(MenuCategory)
class MenuCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "vendor", "sort_order", "is_active")
    list_filter = ("vendor",)
    inlines = [MenuItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "vendor", "price", "is_available", "is_popular")
    list_filter = ("vendor", "is_available", "is_popular")
    search_fields = ("name", "vendor__name")
