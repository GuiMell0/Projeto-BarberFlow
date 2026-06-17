from bookings.domain.entities import AppointmentDraft, AppointmentResult, BarberEntity, ServiceEntity
from bookings.domain.repositories import (
    AppointmentReadRepository,
    AppointmentWriteRepository,
    BarberReadRepository,
    CatalogReadRepository,
)
from bookings.models import Appointment, Barber, ServiceCatalog


class DjangoCatalogRepository(CatalogReadRepository):
    def list_active_services(self):
        return [self._to_entity(service) for service in ServiceCatalog.objects.filter(is_active=True)]

    def get_service_by_slug(self, slug: str) -> ServiceEntity:
        service = ServiceCatalog.objects.get(slug=slug, is_active=True)
        return self._to_entity(service)

    def _to_entity(self, service: ServiceCatalog) -> ServiceEntity:
        return ServiceEntity(
            id=service.id,
            name=service.name,
            slug=service.slug,
            description=service.description,
            price=service.price,
            duration_minutes=service.duration_minutes,
            icon=service.icon,
        )


class DjangoBarberRepository(BarberReadRepository):
    def list_active_barbers(self):
        return [
            BarberEntity(id=barber.id, name=barber.name, bio=barber.bio, avatar_initials=barber.avatar_initials)
            for barber in Barber.objects.filter(is_active=True)
        ]


class DjangoAppointmentRepository(AppointmentReadRepository, AppointmentWriteRepository):
    def has_conflict(self, barber_id, appointment_date, appointment_time) -> bool:
        return Appointment.objects.filter(
            barber_id=barber_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status__in=[Appointment.Status.PENDING, Appointment.Status.PAID, Appointment.Status.CONFIRMED],
        ).exists()

    def create(self, draft: AppointmentDraft, payment_status: str, payment_reference: str, status: str) -> AppointmentResult:
        appointment = Appointment.objects.create(
            customer_id=draft.customer_id,
            service_id=draft.service_id,
            barber_id=draft.barber_id,
            appointment_date=draft.appointment_date,
            appointment_time=draft.appointment_time,
            payment_method=draft.payment_method,
            payment_status=payment_status,
            payment_reference=payment_reference,
            total_price=draft.total_price,
            notes=draft.notes,
            status=status,
        )
        return AppointmentResult(
            appointment_id=appointment.id,
            status=appointment.status,
            payment_status=appointment.payment_status,
            payment_reference=appointment.payment_reference,
        )
