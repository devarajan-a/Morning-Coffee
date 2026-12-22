import json
import os
from datetime import date
from decimal import Decimal
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def get_google_ads_response():
    token = os.getenv("GOOGLE_ADS_ACCESS_TOKEN")
    if not token:
        raise ValueError("GOOGLE_ADS_ACCESS_TOKEN is missing")

    base_url = "https://google-ads-mock-api-1.onrender.com"
    url = f"{base_url.rstrip('/')}/v26/customers/1234567890/googleAds:search"
    body = {"query": "SELECT campaign.id, metrics.conversions FROM campaign"}
    request = Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Google Ads returned HTTP {exc.code}: {error_body}"
        ) from exc


def save_google_ads_raw_response(payload=None):
    from .models import GoogleAdsRawResponse

    if payload is None:
        payload = get_google_ads_response()

    saved = GoogleAdsRawResponse.objects.create(payload=payload)
    return saved.pk


def get_google_claimed_conversions(row):
    metrics = row.get("metrics") or {}
    return Decimal(str(metrics.get("conversions", "0")))


def get_google_conversion_value(row):
    metrics = row.get("metrics") or {}
    return Decimal(str(metrics.get("conversions_value", "0")))


def group_google_claims(payload):
    grouped = {}

    for row in payload.get("results", []):
        campaign = row.get("campaign") or {}
        segments = row.get("segments") or {}
        campaign_id = campaign.get("id")
        report_date = segments.get("date")

        if not campaign_id or not report_date:
            raise ValueError("Google row is missing campaign ID or date")

        key = (campaign_id, report_date)

        if key not in grouped:
            grouped[key] = {
                "campaign_id": campaign_id,
                "campaign_name": campaign.get("name", ""),
                "report_date": report_date,
                "claimed_conversions": Decimal("0"),
                "conversion_value": Decimal("0"),
                "raw_rows": [],
            }

        grouped[key]["claimed_conversions"] += get_google_claimed_conversions(row)
        grouped[key]["conversion_value"] += get_google_conversion_value(row)
        grouped[key]["raw_rows"].append(row)

    return list(grouped.values())


def save_google_claims(payload):
    from analytics.models import PlatformClaim

    grouped_claims = group_google_claims(payload)

    for claim in grouped_claims:
        PlatformClaim.objects.update_or_create(
            platform="google",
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
