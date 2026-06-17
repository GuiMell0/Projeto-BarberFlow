from django.contrib import admin
from .models import NotificationLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("appointment_id", "channel", "message", "created_at")
    list_filter = ("channel",)
