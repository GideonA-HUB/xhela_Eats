"""Seed Warri launch data — vendors, menus, admin user."""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.accounts.models import CustomerProfile
from apps.menus.models import MenuCategory, MenuItem
from apps.riders.models import RiderProfile, RiderStatus
from apps.vendors.models import Vendor, VendorCategory, VendorStatus

User = get_user_model()

VENDORS = [
    {
        "name": "Chicken Republic",
        "slug": "chicken-republic-warri",
        "category": "fast-food",
        "phone": "08012345001",
        "area": "Effurun",
        "items": [
            ("Spicy Chicken Bucket", 4500, "Crispy fried chicken bucket"),
            ("Coleslaw Side", 800, "Fresh coleslaw"),
            ("Jollof Rice Combo", 3200, "Jollof with chicken piece"),
        ],
    },
    {
        "name": "Genesis Restaurant",
        "slug": "genesis-warri",
        "category": "local",
        "phone": "08012345002",
        "area": "Warri-Sapele Road",
        "items": [
            ("Native Soup & Starch", 3500, "Fresh banga soup with starch"),
            ("Fried Rice & Chicken", 2800, "Party-style fried rice"),
            ("Pepper Soup Fish", 4000, "Catfish pepper soup"),
        ],
    },
    {
        "name": "Effurun Kitchen",
        "slug": "effurun-kitchen",
        "category": "local",
        "phone": "08012345003",
        "area": "Effurun",
        "items": [
            ("Egusi & Pounded Yam", 3000, "Homemade egusi soup"),
            ("Suya Plate", 2500, "Spicy beef suya"),
        ],
    },
    {
        "name": "Warri Fresh Mart",
        "slug": "warri-fresh-mart",
        "category": "supermarket",
        "phone": "08012345004",
        "area": "Udu Road",
        "items": [
            ("Grocery Essentials Pack", 5000, "Rice, oil, tomatoes bundle"),
            ("Soft Drinks Crate", 4500, "Assorted sodas"),
        ],
    },
    {
        "name": "Sweet Crust Bakery",
        "slug": "sweet-crust-bakery",
        "category": "pastry",
        "phone": "08012345005",
        "area": "Delta Mall",
        "items": [
            ("Meat Pie (3 pack)", 1500, "Flaky pastry with mince"),
            ("Chocolate Cake Slice", 1200, "Rich chocolate layer cake"),
        ],
    },
]

CATEGORIES = [
    ("Fast Food", "fast-food", "🍗"),
    ("Local Restaurants", "local", "🍲"),
    ("Supermarkets", "supermarket", "🛒"),
    ("Pastry & Bakery", "pastry", "🥐"),
]


class Command(BaseCommand):
    help = "Seed DexiRush Warri demo data"

    def _ensure_user(self, phone: str, password: str, defaults: dict) -> tuple:
        """Create user or fix password if a prior seed run failed mid-save."""
        user, created = User.objects.get_or_create(phone=phone, defaults=defaults)
        if created or not user.has_usable_password():
            user.set_password(password)
            user.save()
        return user, created

    def handle(self, *args, **options):
        self.stdout.write("Seeding DexiRush Warri data...")

        admin, admin_created = self._ensure_user(
            "08000000001",
            "admin12345",
            {
                "email": "admin@dexirush.com",
                "first_name": "DexiRush",
                "last_name": "Admin",
                "role": "owner_admin",
                "is_staff": True,
                "is_superuser": True,
                "is_verified": True,
                "phone_verified": True,
            },
        )
        if admin_created:
            self.stdout.write(self.style.SUCCESS("Created admin: 08000000001 / admin12345"))

        customer, customer_created = self._ensure_user(
            "08000000002",
            "customer123",
            {
                "email": "customer@demo.com",
                "first_name": "Demo",
                "last_name": "Customer",
                "role": "customer",
                "is_verified": True,
                "phone_verified": True,
            },
        )
        if customer_created:
            self.stdout.write(self.style.SUCCESS("Created customer: 08000000002 / customer123"))
        CustomerProfile.objects.get_or_create(user=customer)

        rider_user, rider_created = self._ensure_user(
            "08000000003",
            "rider12345",
            {
                "email": "rider@demo.com",
                "first_name": "Demo",
                "last_name": "Rider",
                "role": "rider",
                "is_verified": True,
            },
        )
        if rider_created:
            self.stdout.write(self.style.SUCCESS("Created rider: 08000000003 / rider12345"))
        profile, _ = RiderProfile.objects.get_or_create(
            user=rider_user,
            defaults={"status": RiderStatus.APPROVED, "is_online": True},
        )
        profile.status = RiderStatus.APPROVED
        profile.save()

        for name, slug, icon in CATEGORIES:
            VendorCategory.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "icon": icon},
            )

        for vdata in VENDORS:
            cat = VendorCategory.objects.get(slug=vdata["category"])
            vendor_phone = vdata["phone"]

            owner, owner_created = self._ensure_user(
                vendor_phone,
                "vendor12345",
                {
                    "email": f"{vdata['slug']}@dexirush.com",
                    "first_name": vdata["name"].split()[0],
                    "last_name": "Vendor",
                    "role": "vendor",
                    "is_verified": True,
                },
            )
            if owner_created:
                self.stdout.write(f"  Vendor user: {vendor_phone}")

            vendor, created = Vendor.objects.get_or_create(
                slug=vdata["slug"],
                defaults={
                    "owner": owner,
                    "name": vdata["name"],
                    "category": cat,
                    "status": VendorStatus.APPROVED,
                    "phone": vendor_phone,
                    "whatsapp_number": vendor_phone,
                    "address": f"{vdata['area']}, Warri, Delta State",
                    "area": vdata["area"],
                    "commission_rate": Decimal("0.15"),
                    "is_open": True,
                    "approved_by": admin,
                },
            )
            if created:
                self.stdout.write(f"  Vendor: {vendor.name}")

            menu_cat, _ = MenuCategory.objects.get_or_create(
                vendor=vendor, name="Popular", defaults={"sort_order": 0}
            )
            for item_name, price, desc in vdata["items"]:
                MenuItem.objects.get_or_create(
                    vendor=vendor,
                    name=item_name,
                    defaults={
                        "category": menu_cat,
                        "price": price,
                        "description": desc,
                        "is_available": True,
                        "is_popular": True,
                    },
                )

        from apps.core.models import SiteSettings

        SiteSettings.load()
        self.stdout.write(self.style.SUCCESS("Site settings initialized."))
        self.stdout.write(self.style.SUCCESS("Warri seed data complete."))
