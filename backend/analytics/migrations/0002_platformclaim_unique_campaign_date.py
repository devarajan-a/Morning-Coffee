from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("analytics", "0001_initial"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="platformclaim",
            constraint=models.UniqueConstraint(
                fields=["platform", "campaign_id", "report_date"],
                name="unique_platform_campaign_date",
            ),
        ),
    ]
