from urllib.error import HTTPError, URLError

from django.core.management.base import BaseCommand, CommandError

from orders.shopify import save_shopify_raw_response


class Command(BaseCommand):
    help = "Fetch and save one raw Shopify response."

    def handle(self, *args, **options):
        try:
            row_id = save_shopify_raw_response()
        except HTTPError as exc:
            raise CommandError(f"Shopify request returned HTTP {exc.code}.") from exc
        except (URLError, TimeoutError) as exc:
            raise CommandError("Could not reach the Shopify mock.") from exc
        except ValueError as exc:
            raise CommandError(f"Could not read the Shopify response: {exc}") from exc

        self.stdout.write(self.style.SUCCESS(f"Saved Shopify raw row ID: {row_id}"))
