from datetime import timedelta

from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from .models import GoogleAdsSyncSchedule, MetaAdsSyncSchedule
from .google_ads import (
    get_google_ads_response,
    save_google_ads_raw_response,
    save_google_claims,
)
from .meta_ads import (
    get_meta_ads_response,
    save_meta_ads_raw_response,
    save_meta_claims,
)


@shared_task
def collect_meta_ads_raw_task():
    schedule = MetaAdsSyncSchedule.objects.first()

    try:
        payload = get_meta_ads_response()
        raw_response_id = save_meta_ads_raw_response(payload)
        save_meta_claims(payload)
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
def collect_google_ads_raw_task():
    schedule = GoogleAdsSyncSchedule.objects.first()

    try:
        payload = get_google_ads_response()
        raw_response_id = save_google_ads_raw_response(payload)
        save_google_claims(payload)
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
def check_meta_ads_sync_schedule_task():
    schedule = MetaAdsSyncSchedule.objects.first()

    if schedule is None or schedule.mode == MetaAdsSyncSchedule.Mode.MANUAL:
        return "No automatic Meta sync configured"

    intervals = {
        MetaAdsSyncSchedule.Mode.EVERY_2_HOURS: timedelta(hours=2),
        MetaAdsSyncSchedule.Mode.EVERY_6_HOURS: timedelta(hours=6),
        MetaAdsSyncSchedule.Mode.EVERY_12_HOURS: timedelta(hours=12),
        MetaAdsSyncSchedule.Mode.EVERY_24_HOURS: timedelta(hours=24),
    }
    interval = intervals.get(schedule.mode)

    if interval is None:
        return "Unknown Meta sync interval"

    now = timezone.now()
    due_at = schedule.last_synced_at + interval if schedule.last_synced_at else None

    if due_at is not None and now < due_at:
        return "Meta sync is not due"

    lock_expired_before = now - timedelta(minutes=10)
    lock_claimed = MetaAdsSyncSchedule.objects.filter(pk=schedule.pk).filter(
        Q(sync_queued_at__isnull=True)
        | Q(sync_queued_at__lt=lock_expired_before)
    ).update(sync_queued_at=now)

    if not lock_claimed:
        return "A Meta sync is already queued or running"

    try:
        collect_meta_ads_raw_task.delay()
    except Exception:
        MetaAdsSyncSchedule.objects.filter(
            pk=schedule.pk,
            sync_queued_at=now,
        ).update(sync_queued_at=None)
        raise

    return "Meta sync queued"


@shared_task
def check_google_ads_sync_schedule_task():
    schedule = GoogleAdsSyncSchedule.objects.first()

    if schedule is None or schedule.mode == GoogleAdsSyncSchedule.Mode.MANUAL:
        return "No automatic Google sync configured"

    intervals = {
        GoogleAdsSyncSchedule.Mode.EVERY_2_HOURS: timedelta(hours=2),
        GoogleAdsSyncSchedule.Mode.EVERY_6_HOURS: timedelta(hours=6),
        GoogleAdsSyncSchedule.Mode.EVERY_12_HOURS: timedelta(hours=12),
        GoogleAdsSyncSchedule.Mode.EVERY_24_HOURS: timedelta(hours=24),
    }
    interval = intervals.get(schedule.mode)

    if interval is None:
        return "Unknown Google sync interval"

    now = timezone.now()
    due_at = schedule.last_synced_at + interval if schedule.last_synced_at else None

    if due_at is not None and now < due_at:
        return "Google sync is not due"

    lock_expired_before = now - timedelta(minutes=10)
    lock_claimed = GoogleAdsSyncSchedule.objects.filter(pk=schedule.pk).filter(
        Q(sync_queued_at__isnull=True)
        | Q(sync_queued_at__lt=lock_expired_before)
    ).update(sync_queued_at=now)

    if not lock_claimed:
        return "A Google sync is already queued or running"

    try:
        collect_google_ads_raw_task.delay()
    except Exception:
        GoogleAdsSyncSchedule.objects.filter(
            pk=schedule.pk,
            sync_queued_at=now,
        ).update(sync_queued_at=None)
        raise

    return "Google sync queued"
