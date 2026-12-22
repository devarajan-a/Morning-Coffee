from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0005_shopify_sync_schedule_intervals"),
    ]

    operations = [
        migrations.AddField(
            model_name="shopifysyncschedule",
            name="last_synced_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]


