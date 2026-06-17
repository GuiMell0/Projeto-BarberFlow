from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("cadastro/", views.register, name="register"),
    path("servicos/", views.services, name="services"),
    path("servicos/<slug:slug>/agendar/", views.schedule_service, name="schedule_service"),
    path("confirmar/", views.confirm_appointment, name="confirm_appointment"),
    path("agendamento/sucesso/<int:appointment_id>/", views.appointment_success, name="appointment_success"),
]
