from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'type', 'lu', 'date_creation')
    list_filter = ('type', 'lu', 'date_creation')
    search_fields = ('user__username', 'message')
    actions = ['marquer_lus', 'marquer_non_lus']

    def marquer_lus(self, request, queryset):
        count = queryset.update(lu=True)
        self.message_user(request, f"{count} notification(s) marquée(s) comme lues.")
    marquer_lus.short_description = "Marquer comme lues"

    def marquer_non_lus(self, request, queryset):
        count = queryset.update(lu=False)
        self.message_user(request, f"{count} notification(s) marquée(s) comme non lues.")
    marquer_non_lus.short_description = "Marquer comme non lues"