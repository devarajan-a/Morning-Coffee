from django.urls import path

from analytics.views import first_party_attribution_summary


urlpatterns = [
    path(
        "first-party-summary/",
        first_party_attribution_summary,
        name="first-party-summary",
    ),
]
