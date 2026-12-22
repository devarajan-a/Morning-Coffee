import json
from datetime import timezone as datetime_timezone

from django.core.management.base import BaseCommand
from django.db import connections
from django.utils import timezone

from analytics.models import FirstPartyPurchaseEvent


class Command(BaseCommand):
    help = "Load mock first-party events from the source database"

    def handle(self, *args, **options):
        with connections["first_party_source"].cursor() as cursor:
            cursor.execute(
                """
                SELECT event_id, purchase_event_id, event_name,
                       event_time_utc, gclid, fbclid, value, currency,
                       raw_payload
                FROM purchase_events
                ORDER BY event_time_utc
                """
            )
            source_rows = cursor.fetchall()

        created_count = 0
        updated_count = 0

        for row in source_rows:
            (
                event_id,
                purchase_event_id,
                event_name,
                event_time_utc,
                gclid,
                fbclid,
                value,
                currency,
                raw_payload,
            ) = row

            if isinstance(raw_payload, (str, bytes, bytearray)):
                raw_payload = json.loads(raw_payload)

            event_time = timezone.make_aware(
                event_time_utc,
                datetime_timezone.utc,
            )

            _, created = FirstPartyPurchaseEvent.objects.update_or_create(
                event_id=event_id,
                defaults={
                    "purchase_event_id": purchase_event_id,
                    "event_name": event_name,
                    "event_time": event_time,
                    "gclid": gclid,
                    "fbclid": fbclid,
                    "value": value,
                    "currency": currency,
                    "raw_payload": raw_payload,
                },
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            f"Loaded {len(source_rows)} events "
            f"({created_count} created, {updated_count} updated)."
        )
