from django.contrib import admin
from .models import Appointment, Barber, ServiceCatalog


@admin.register(ServiceCatalog)
class ServiceCatalogAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_minutes", "is_active")
    list_filter = ("is_active",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display = ("name", "avatar_initials", "is_active")
    list_filter = ("is_active",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("customer", "service", "barber", "appointment_date", "appointment_time", "status", "payment_method")
    list_filter = ("status", "payment_method", "appointment_date", "barber")
    search_fields = ("customer__username", "customer__email", "service__name", "barber__name")
