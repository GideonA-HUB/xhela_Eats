import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("orders", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="PaymentTransaction",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("provider", models.CharField(choices=[("paystack", "Paystack"), ("flutterwave", "Flutterwave"), ("cod", "Cash on Delivery")], max_length=20)),
                ("amount", models.PositiveIntegerField()),
                ("status", models.CharField(choices=[("pending", "Pending"), ("success", "Success"), ("failed", "Failed"), ("refunded", "Refunded"), ("refund_pending", "Refund Pending")], db_index=True, default="pending", max_length=20)),
                ("reference", models.CharField(db_index=True, max_length=100, unique=True)),
                ("provider_reference", models.CharField(blank=True, max_length=255)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="payment_transactions", to="orders.order")),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
