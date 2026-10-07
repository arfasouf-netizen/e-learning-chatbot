from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import LoginAttempt, ConnexionLog

@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ['username', 'ip_address', 'timestamp', 'successful']
    list_filter = ['successful', 'timestamp']
    search_fields = ['username', 'ip_address']
    date_hierarchy = 'timestamp'

@admin.register(ConnexionLog)
class ConnexionLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'ip_address', 'page_visited', 'date']
    list_filter = ['date']
    search_fields = ['user__username', 'ip_address']
    date_hierarchy = 'date'
    readonly_fields = ['user', 'ip_address', 'user_agent', 'page_visited', 'date']