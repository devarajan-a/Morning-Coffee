from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("integrations", "0003_meta_ads_sync_schedule"),
    ]

    operations = [
        migrations.CreateModel(
            name="GoogleAdsSyncSchedule",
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
                (
                    "mode",
                    models.CharField(
                        choices=[
                            ("manual", "Manual only"),
                            ("every_2_hours", "Every 2 hours"),
                            ("every_6_hours", "Every 6 hours"),
                            ("every_12_hours", "Every 12 hours"),
                            ("every_24_hours", "Every 24 hours"),
                        ],
                        default="manual",
                        max_length=16,
                    ),
                ),
                ("last_synced_at", models.DateTimeField(blank=True, null=True)),
                ("sync_queued_at", models.DateTimeField(blank=True, null=True)),
            ],
        ),
    ]
