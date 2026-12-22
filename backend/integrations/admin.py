from django.contrib import admin
from .models import GoogleAdsSyncSchedule, MetaAdsSyncSchedule

admin.site.register(MetaAdsSyncSchedule)
admin.site.register(GoogleAdsSyncSchedule)
