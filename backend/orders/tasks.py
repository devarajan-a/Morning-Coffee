from datetime import timedelta

from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from .models import ShopifySyncSchedule
from .shopify import (
    get_orders_from_shopify,
    save_shopify_raw_response,
    sync_shopify_orders,
)


@shared_task
def collect_shopify_raw_task():
    schedule = ShopifySyncSchedule.objects.first()

    try:
        payload = get_orders_from_shopify(full_response=True)
        raw_response_id = save_shopify_raw_response(payload)
        sync_shopify_orders(payload["orders"])
    except Exception:
        if schedule is not None:
            schedule.sync_queued_at = None
            schedule.save(update_fields=["sync_queued_at"])
        raise

    if schedule is not None:
        schedule.last_synced_at = timezone.now()
        schedule.sync_queued_at = None
        schedule.save(update_fields=["last_synced_at", "sync_queued_at"])

    return raw_response_id


@shared_task
def check_shopify_sync_schedule_task():
    schedule = ShopifySyncSchedule.objects.first()

    if schedule is None or schedule.mode == ShopifySyncSchedule.Mode.MANUAL:
        return "No automatic sync configured"

    intervals = {
        ShopifySyncSchedule.Mode.EVERY_2_HOURS: timedelta(hours=2),
        ShopifySyncSchedule.Mode.EVERY_6_HOURS: timedelta(hours=6),
        ShopifySyncSchedule.Mode.EVERY_12_HOURS: timedelta(hours=12),
        ShopifySyncSchedule.Mode.EVERY_24_HOURS: timedelta(hours=24),
    }
    interval = intervals.get(schedule.mode)

    if interval is None:
        return "Unknown sync interval"

    now = timezone.now()
    due_at = schedule.last_synced_at + interval if schedule.last_synced_at else None

    if due_at is not None and now < due_at:
        return "Shopify sync is not due"

    lock_expired_before = now - timedelta(minutes=10)
    lock_claimed = ShopifySyncSchedule.objects.filter(pk=schedule.pk).filter(
        Q(sync_queued_at__isnull=True)
        | Q(sync_queued_at__lt=lock_expired_before)
    ).update(sync_queued_at=now)

    if not lock_claimed:
        return "A Shopify sync is already queued or running"

    try:
        collect_shopify_raw_task.delay()
    except Exception:
        ShopifySyncSchedule.objects.filter(
            pk=schedule.pk,
            sync_queued_at=now,
        ).update(sync_queued_at=None)
        raise

    return "Shopify sync queued"
