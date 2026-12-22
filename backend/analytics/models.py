from django.db import models


class PlatformClaim(models.Model):

    PLATFORM_CHOICES = [
        ('google', 'Google Ads'),
        ('meta', 'Meta Ads'),
    ]

    platform = models.CharField(
        max_length=20,
        choices=PLATFORM_CHOICES
    )

    campaign_id = models.CharField(max_length=100, blank=True)
    campaign_name = models.CharField(max_length=255, blank=True)

    report_date = models.DateField(null=True, blank=True)

    claimed_conversions = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    conversion_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    raw_payload = models.JSONField(default=dict)

    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["platform", "campaign_id", "report_date"],
                name="unique_platform_campaign_date",
            ),
        ]

    def __str__(self):
        return f"{self.platform} - {self.campaign_name}"


class FirstPartyPurchaseEvent(models.Model):
    event_id = models.CharField(max_length=100, unique=True)
    purchase_event_id = models.CharField(max_length=255, db_index=True)
    event_name = models.CharField(max_length=50, default="Purchase")
    event_time = models.DateTimeField()
    gclid = models.CharField(max_length=500, blank=True)
    fbclid = models.CharField(max_length=500, blank=True)
    value = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10)
    raw_payload = models.JSONField(default=dict)

    def __str__(self):
        return self.event_id
