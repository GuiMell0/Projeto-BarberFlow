from datetime import date, time, timedelta

from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from bookings.application.dtos import ScheduleAppointmentInput
from bookings.application.use_cases import BookingFlowFacade
from bookings.infrastructure.django_repositories import (
    DjangoAppointmentRepository,
    DjangoBarberRepository,
    DjangoCatalogRepository,
)
from bookings.infrastructure.gateways import RequestsNotificationGateway, RequestsPaymentGateway
from bookings.models import Appointment, ServiceCatalog

from .forms import ConfirmAppointmentForm, ScheduleForm, UserRegistrationForm


def build_facade() -> BookingFlowFacade:
    catalog_repository = DjangoCatalogRepository()
    barber_repository = DjangoBarberRepository()
    appointment_repository = DjangoAppointmentRepository()
    return BookingFlowFacade(
        catalog_repository=catalog_repository,
        barber_repository=barber_repository,
        appointment_repository=appointment_repository,
        payment_gateway=RequestsPaymentGateway(),
        notification_gateway=RequestsNotificationGateway(),
    )


def index(request):
    if request.user.is_authenticated:
        return redirect("services")
    return redirect("login")


def register(request):
    if request.user.is_authenticated:
        return redirect("services")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            messages.success(request, "Cadastro realizado com sucesso. Agora é só escolher seu serviço.")
            return redirect("services")
    else:
        form = UserRegistrationForm()

    return render(request, "bookings/register.html", {"form": form})


@login_required
def services(request):
    facade = build_facade()
    return render(request, "bookings/services.html", {"services": facade.list_services()})


@login_required
def schedule_service(request, slug):
    facade = build_facade()
    service = facade.get_service(slug)
    barbers = list(facade.list_barbers())
    time_slots = ["09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00", "17:00", "18:00"]
    default_date = date.today() + timedelta(days=1)

    if request.method == "POST":
        form = ScheduleForm(request.POST)
        if form.is_valid():
            request.session["pending_appointment"] = {
                "service_slug": slug,
                "barber_id": form.cleaned_data["barber_id"],
                "appointment_date": form.cleaned_data["appointment_date"].isoformat(),
                "appointment_time": form.cleaned_data["appointment_time"].strftime("%H:%M"),
                "payment_method": form.cleaned_data["payment_method"],
                "notes": form.cleaned_data["notes"],
            }
            return redirect("confirm_appointment")
    else:
        first_barber_id = barbers[0].id if barbers else ""
        form = ScheduleForm(initial={"appointment_date": default_date, "barber_id": first_barber_id, "appointment_time": "10:00", "payment_method": "pix"})

    return render(
        request,
        "bookings/schedule.html",
        {"service": service, "barbers": barbers, "time_slots": time_slots, "form": form},
    )


@login_required
def confirm_appointment(request):
    pending = request.session.get("pending_appointment")
    if not pending:
        messages.warning(request, "Escolha um serviço antes de confirmar o agendamento.")
        return redirect("services")

    service = get_object_or_404(ServiceCatalog, slug=pending["service_slug"], is_active=True)
    barber_repository = DjangoBarberRepository()
    selected_barber = next((barber for barber in barber_repository.list_active_barbers() if barber.id == int(pending["barber_id"])), None)

    if request.method == "POST":
        form = ConfirmAppointmentForm(request.POST)
        if form.is_valid():
            facade = build_facade()
            appointment_date = date.fromisoformat(pending["appointment_date"])
            appointment_hour, appointment_minute = [int(part) for part in pending["appointment_time"].split(":")]
            appointment_time = time(appointment_hour, appointment_minute)

            try:
                result = facade.schedule(
                    ScheduleAppointmentInput(
                        customer_id=request.user.id,
                        service_slug=pending["service_slug"],
                        barber_id=int(pending["barber_id"]),
                        appointment_date=appointment_date,
                        appointment_time=appointment_time,
                        payment_method=pending["payment_method"],
                        notes=pending.get("notes", ""),
                    )
                )
            except ValueError as error:
                messages.error(request, str(error))
                return redirect("schedule_service", slug=pending["service_slug"])

            request.session.pop("pending_appointment", None)
            messages.success(request, "Agendamento confirmado com sucesso.")
            return redirect("appointment_success", appointment_id=result.appointment_id)
    else:
        form = ConfirmAppointmentForm()

    payment_label = dict(Appointment.PaymentMethod.choices).get(pending["payment_method"], pending["payment_method"])
    return render(
        request,
        "bookings/confirm.html",
        {"service": service, "barber": selected_barber, "pending": pending, "payment_label": payment_label, "form": form},
    )


@login_required
def appointment_success(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, customer=request.user)
    return render(request, "bookings/success.html", {"appointment": appointment})
