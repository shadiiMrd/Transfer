from django.contrib import admin
from .models import *

class TravelAdmin(admin.ModelAdmin):
    list_display = ('created_at',)

admin.site.register(Car)
admin.site.register(Travel , TravelAdmin)
admin.site.register(TravelLocation)