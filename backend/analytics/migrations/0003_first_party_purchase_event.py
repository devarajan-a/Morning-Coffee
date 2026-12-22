from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("analytics", "0002_platformclaim_unique_campaign_date"),
    ]

    operations = [
        migrations.CreateModel(
            name="FirstPartyPurchaseEvent",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("event_id", models.CharField(max_length=100, unique=True)),
                (
                    "purchase_event_id",
                    models.CharField(db_index=True, max_length=255),
                ),
                (
                    "event_name",
                    models.CharField(default="Purchase", max_length=50),
                ),
                ("event_time", models.DateTimeField()),
                ("gclid", models.CharField(blank=True, max_length=500)),
                ("fbclid", models.CharField(blank=True, max_length=500)),
                ("value", models.DecimalField(decimal_places=2, max_digits=12)),
                ("currency", models.CharField(max_length=10)),
                ("raw_payload", models.JSONField(default=dict)),
            ],
        ),
    ]
