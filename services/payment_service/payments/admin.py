from django.contrib import admin
from .models import PaymentLog


@admin.register(PaymentLog)
class PaymentLogAdmin(admin.ModelAdmin):
    list_display = ("method", "amount", "customer_id", "status", "reference", "created_at")
    list_filter = ("method", "status")
