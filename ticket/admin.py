from django.contrib import admin

from ticket.models import *


class TicketAdmin(admin.ModelAdmin):
    list_display = ('subject', 'status', 'is_reply', 'created')


admin.site.register(Ticket, TicketAdmin)
