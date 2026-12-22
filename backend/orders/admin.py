from django.contrib import admin
from .models import ShopifyOrder, ShopifySyncSchedule

admin.site.register(ShopifyOrder)
admin.site.register(ShopifySyncSchedule)