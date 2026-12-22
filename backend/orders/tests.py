import json
from io import BytesIO, StringIO
from unittest.mock import patch
from urllib.error import URLError

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from .models import ShopifyOrder, ShopifyRawResponse
from .shopify import save_shopify_raw_response


class ShopifyRawResponseTests(TestCase):
    def setUp(self):
        token = patch.dict("os.environ", {"SHOPIFY_ACCESS_TOKEN": "test-only"})
        token.start()
        self.addCleanup(token.stop)

        self.payload = {
            "orders": [{"id": 1001, "name": "#1001", "total_price": "12.50"}],
            "metadata": {"source": "test-fixture"},
        }

    def mock_response(self):
        return BytesIO(json.dumps(self.payload).encode("utf-8"))

    def test_raw_save_preserves_full_response(self):
        with patch("orders.shopify.urlopen", return_value=self.mock_response()) as request:
            raw_id = save_shopify_raw_response()

        row = ShopifyRawResponse.objects.get(pk=raw_id)
        self.assertEqual(row.payload, self.payload)
        self.assertIsNotNone(row.fetched_at)
        self.assertEqual(ShopifyRawResponse.objects.count(), 1)
        self.assertEqual(ShopifyOrder.objects.count(), 0)
        self.assertEqual(request.call_args.args[0].get_method(), "GET")

    def test_collect_command_prints_saved_row_id(self):
        output = StringIO()
        with patch("orders.shopify.urlopen", return_value=self.mock_response()):
            call_command("collect_shopify_raw", stdout=output)

        row = ShopifyRawResponse.objects.get()
        self.assertEqual(row.payload, self.payload)
        self.assertEqual(output.getvalue().strip(), f"Saved Shopify raw row ID: {row.pk}")

    def test_failed_fetch_does_not_save_raw_data(self):
        with patch("orders.shopify.urlopen", side_effect=URLError("offline")):
            with self.assertRaisesMessage(CommandError, "Could not reach the Shopify mock."):
                call_command("collect_shopify_raw", stdout=StringIO())

        self.assertEqual(ShopifyRawResponse.objects.count(), 0)
