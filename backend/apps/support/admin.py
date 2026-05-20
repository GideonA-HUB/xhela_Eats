from django.contrib import admin

from apps.support.models import SupportTicket


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("ticket_number", "user", "subject", "status", "priority", "created_at")
    list_filter = ("status", "priority")
    search_fields = ("ticket_number", "subject", "user__phone")
