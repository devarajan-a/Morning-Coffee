import json
import os
from datetime import date
from decimal import Decimal
from urllib.request import Request, urlopen


def get_meta_ads_response():
    token = os.getenv("META_ADS_ACCESS_TOKEN")
    if not token:
        raise ValueError("META_ADS_ACCESS_TOKEN is missing")

    request = Request(
        "https://meta-ads-mock-api.onrender.com/v27.0/act_123456789/insights",
        headers={"Authorization": f"Bearer {token}"},
        method="GET",
    )
    with urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def save_meta_ads_raw_response(payload=None):
    from .models import MetaAdsRawResponse

    if payload is None:
        payload = get_meta_ads_response()

    saved = MetaAdsRawResponse.objects.create(payload=payload)
    return saved.pk


def get_meta_claimed_purchases(row):
    for action in row.get("actions", []):
        if action.get("action_type") == "purchase":
            return Decimal(action["value"])

    return Decimal("0")


def get_meta_purchase_value(row):
    for action in row.get("action_values", []):
        if action.get("action_type") == "purchase":
            return Decimal(action["value"])

    return Decimal("0")

def group_meta_claims(payload):
    grouped = {}

    for row in payload.get("data", []):
        if row["date_start"] != row["date_stop"]:
            raise ValueError("Expected one day of Meta data per row")

        key = (row["campaign_id"], row["date_start"])

        if key not in grouped:
            grouped[key] = {
                "campaign_id": row["campaign_id"],
                "campaign_name": row["campaign_name"],
                "report_date": row["date_start"],
                "claimed_conversions": Decimal("0"),
                "conversion_value": Decimal("0"),
                "raw_rows": [],
            }

        grouped[key]["claimed_conversions"] += get_meta_claimed_purchases(row)
        grouped[key]["conversion_value"] += get_meta_purchase_value(row)
        grouped[key]["raw_rows"].append(row)

    return list(grouped.values())


def save_meta_claims(payload):
    from analytics.models import PlatformClaim

    grouped_claims = group_meta_claims(payload)

    for claim in grouped_claims:
        PlatformClaim.objects.update_or_create(
            platform="meta",
            campaign_id=claim["campaign_id"],
            report_date=date.fromisoformat(claim["report_date"]),
            defaults={
                "campaign_name": claim["campaign_name"],
                "claimed_conversions": claim["claimed_conversions"],
                "conversion_value": claim["conversion_value"],
                "raw_payload": claim["raw_rows"],
            },
        )

    return len(grouped_claims)
