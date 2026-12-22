from django.db import models


class MetaAdsRawResponse(models.Model):
    payload = models.JSONField()
    fetched_at = models.DateTimeField(auto_now_add=True)


class GoogleAdsRawResponse(models.Model):
    payload = models.JSONField()
    fetched_at = models.DateTimeField(auto_now_add=True)


class MetaAdsSyncSchedule(models.Model):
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


class GoogleAdsSyncSchedule(models.Model):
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
