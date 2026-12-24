from django.contrib import admin
from .models import *


class TravelAdmin(admin.ModelAdmin):
    list_filter = ('id', 'created_at',)
    search_fields = ('id', 'passenger', 'driver', 'status', 'start_address', 'end_address')


admin.site.register(Car)
admin.site.register(Travel, TravelAdmin)
admin.site.register(TravelLocation)
admin.site.register(TravelRate)
