from django.db.models import Sum

from analytics.models import FirstPartyPurchaseEvent, PlatformClaim
from orders.models import ShopifyOrder


def get_first_party_attribution_summary(report_date):
    orders = ShopifyOrder.objects.filter(order_date__date=report_date)
    events = FirstPartyPurchaseEvent.objects.filter(event_time__date=report_date)
    claims = PlatformClaim.objects.filter(report_date=report_date)

    summary = {
        "shopify_total_orders": orders.count(),
        "google": 0,
        "meta": 0,
        "unattributed": 0,
        "ambiguous": 0,
        "no_first_party_event": 0,
        "first_party_total_sales": 0,
        "google_first_party_sales": 0,
        "meta_first_party_sales": 0,
    }

    for order in orders:
        event = events.filter(
            purchase_event_id=order.purchase_event_id
        ).first()

        if not event:
            summary["no_first_party_event"] += 1
        else:
            summary["first_party_total_sales"] += event.value

            if event.gclid and event.fbclid:
                summary["ambiguous"] += 1
            elif event.gclid:
                summary["google"] += 1
                summary["google_first_party_sales"] += event.value
            elif event.fbclid:
                summary["meta"] += 1
                summary["meta_first_party_sales"] += event.value
            else:
                summary["unattributed"] += 1

    google_claims = claims.filter(
        platform="google"
    ).aggregate(total=Sum("claimed_conversions"))["total"]

    summary["google_claimed_conversions"] = google_claims or 0

    meta_claims = claims.filter(
        platform="meta"
    ).aggregate(total=Sum("claimed_conversions"))["total"]

    summary["meta_claimed_conversions"] = meta_claims or 0

    shopify_sales = orders.aggregate(total=Sum("total_price"))["total"]
    summary["shopify_total_sales"] = shopify_sales or 0

    google_sales = claims.filter(
        platform="google"
    ).aggregate(total=Sum("conversion_value"))["total"]
    summary["google_claimed_sales"] = google_sales or 0

    meta_sales = claims.filter(
        platform="meta"
    ).aggregate(total=Sum("conversion_value"))["total"]
    summary["meta_claimed_sales"] = meta_sales or 0

    return summary
