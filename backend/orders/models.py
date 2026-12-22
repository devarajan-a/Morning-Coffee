from django.db import models


class ShopifyOrder(models.Model):
    shopify_order_id = models.CharField(max_length=100, unique=True)
    order_name = models.CharField(max_length=50, blank=True)
    order_date = models.DateTimeField(null=True, blank=True)
    currency = models.CharField(max_length=10, default="USD")
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    current_total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    financial_status = models.CharField(max_length=30, blank=True)
    fulfillment_status = models.CharField(max_length=30, blank=True)

    gclid = models.CharField(max_length=500, blank=True)
    fbclid = models.CharField(max_length=500, blank=True)
    purchase_event_id = models.CharField(max_length=255, blank=True)

    raw_payload = models.JSONField(default=dict)
    synced_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.order_name or self.shopify_order_id

class ShopifyRawResponse(models.Model):
    payload = models.JSONField()
    fetched_at = models.DateTimeField(auto_now_add=True)


class ShopifySyncSchedule(models.Model):
    class Mode(models.TextChoices):
        MANUAL = "manual", "Manual only"
        EVERY_2_HOURS = "every_2_hours", "Every 2 hours"
        EVERY_6_HOURS = "every_6_hours", "Every 6 hours"
        EVERY_12_HOURS = "every_12_hours", "Every 12 hours"
        EVERY_24_HOURS = "every_24_hours", "Every 24 hours"

    mode = models.CharField(
        max_length=16,
        choices=Mode.choices,
        default=Mode.MANUAL,
    )
    last_synced_at = models.DateTimeField(null=True, blank=True)
    sync_queued_at = models.DateTimeField(null=True, blank=True)
