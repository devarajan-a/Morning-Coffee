from django.http import JsonResponse
from django.utils.dateparse import parse_date

from analytics.services import get_first_party_attribution_summary


def first_party_attribution_summary(request):
    try:
        report_date = parse_date(request.GET.get("date", ""))
    except ValueError:
        report_date = None

    if report_date is None:
        return JsonResponse(
            {"error": "Provide a valid date in YYYY-MM-DD format."},
            status=400,
        )

    summary = get_first_party_attribution_summary(report_date)
    return JsonResponse(summary)
