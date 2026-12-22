from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0006_shopifysyncschedule_last_synced_at"),
    ]

    operations = [
        migrations.AddField(
            model_name="shopifysyncschedule",
            name="sync_queued_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
