import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError


def get_orders_from_shopify(*, full_response=False):
    access_token = os.getenv("SHOPIFY_ACCESS_TOKEN")

    if not access_token:
        raise ValueError("SHOPIFY_ACCESS_TOKEN is missing")

    base_url = "https://shopify-mock-server.onrender.com"
    endpoint = "/admin/api/2026-10/orders.json"
    params = {"status": "any"}
    url = f"{base_url}{endpoint}?{urlencode(params)}"
    request = Request(
        url,
        headers={"X-Shopify-Access-Token": access_token},
        method="GET",
    )

    try:
        with urlopen(request, timeout=60) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Shopify returned HTTP {exc.code}: {error_body}"
        ) from exc
    return response_data if full_response else response_data["orders"]


def save_shopify_raw_response(payload=None):
    from .models import ShopifyRawResponse

    if payload is None:
        payload = get_orders_from_shopify(full_response=True)

    saved = ShopifyRawResponse.objects.create(payload=payload)
    return saved.pk


def sync_shopify_orders(orders=None):
    from .models import ShopifyOrder
    from django.utils.dateparse import parse_datetime

    if orders is None:
        orders = get_orders_from_shopify()

    created_count = 0

    for order in orders:
        _, created = ShopifyOrder.objects.update_or_create(
            shopify_order_id=str(order["id"]),
            defaults={
                "order_name": order.get("name", ""),
                "order_date": parse_datetime(order["created_at"]),
                "currency": order["currency"],
                "total_price": order["total_price"],
                "current_total_price": order.get(
                    "current_total_price", order["total_price"]
                ),
                "financial_status": order.get("financial_status") or "",
                "fulfillment_status": order.get("fulfillment_status") or "",
                "gclid": order.get("gclid") or "",
                "fbclid": order.get("fbclid") or "",
                "purchase_event_id": order.get("purchase_event_id") or "",
                "raw_payload": order,
            }
        )

        if created:
            created_count += 1

    return {
        "fetched": len(orders),
        "created": created_count,
        "updated": len(orders) - created_count
    }
