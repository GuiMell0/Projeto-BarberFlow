from typing import Iterable

from bookings.domain.entities import AppointmentResult
from bookings.domain.factories import AppointmentFactory
from bookings.domain.policies import BookingPolicy
from bookings.domain.repositories import (
    AppointmentReadRepository,
    AppointmentWriteRepository,
    BarberReadRepository,
    CatalogReadRepository,
)
from bookings.domain.states import PendingState

from .dtos import ScheduleAppointmentInput, ServiceCardOutput


class ListServicesUseCase:
    def __init__(self, catalog_repository: CatalogReadRepository):
        self.catalog_repository = catalog_repository

    def execute(self) -> Iterable[ServiceCardOutput]:
        services = self.catalog_repository.list_active_services()
        return [
            ServiceCardOutput(
                id=service.id,
                name=service.name,
                slug=service.slug,
                description=service.description,
                price=service.price,
                duration_minutes=service.duration_minutes,
                icon=service.icon,
            )
            for service in services
        ]


class CreateAppointmentUseCase:
    def __init__(
        self,
        *,
        catalog_repository: CatalogReadRepository,
        appointment_reader: AppointmentReadRepository,
        appointment_writer: AppointmentWriteRepository,
        payment_gateway,
        notification_gateway,
        policy: BookingPolicy | None = None,
        factory: AppointmentFactory | None = None,
    ):
        self.catalog_repository = catalog_repository
        self.appointment_reader = appointment_reader
        self.appointment_writer = appointment_writer
        self.payment_gateway = payment_gateway
        self.notification_gateway = notification_gateway
        self.policy = policy or BookingPolicy()
        self.factory = factory or AppointmentFactory()

    def execute(self, data: ScheduleAppointmentInput) -> AppointmentResult:
        self.policy.ensure_payment_method_is_supported(data.payment_method)
        self.policy.ensure_slot_is_not_in_the_past(data.appointment_date, data.appointment_time)

        has_conflict = self.appointment_reader.has_conflict(data.barber_id, data.appointment_date, data.appointment_time)
        self.policy.ensure_slot_is_available(has_conflict)

        service = self.catalog_repository.get_service_by_slug(data.service_slug)
        draft = self.factory.create_draft(
            customer_id=data.customer_id,
            service=service,
            barber_id=data.barber_id,
            appointment_date=data.appointment_date,
            appointment_time=data.appointment_time,
            payment_method=data.payment_method,
            notes=data.notes,
        )

        payment = self.payment_gateway.process(
            amount=draft.total_price,
            method=draft.payment_method,
            customer_id=draft.customer_id,
        )

        state = PendingState()
        next_state = state.pay().confirm() if payment.status == "paid" else state.confirm()

        result = self.appointment_writer.create(
            draft=draft,
            payment_status=payment.status,
            payment_reference=payment.reference,
            status=next_state.name,
        )

        self.notification_gateway.send_confirmation(result.appointment_id)
        return result


class BookingFlowFacade:
    """Facade: simplifica o uso dos casos de uso pela camada web."""

    def __init__(self, catalog_repository, barber_repository, appointment_repository, payment_gateway, notification_gateway):
        self.catalog_repository = catalog_repository
        self.barber_repository = barber_repository
        self.appointment_repository = appointment_repository
        self.payment_gateway = payment_gateway
        self.notification_gateway = notification_gateway

    def list_services(self):
        return ListServicesUseCase(self.catalog_repository).execute()

    def get_service(self, slug: str):
        return self.catalog_repository.get_service_by_slug(slug)

    def list_barbers(self):
        return self.barber_repository.list_active_barbers()

    def schedule(self, data: ScheduleAppointmentInput):
        use_case = CreateAppointmentUseCase(
            catalog_repository=self.catalog_repository,
            appointment_reader=self.appointment_repository,
            appointment_writer=self.appointment_repository,
            payment_gateway=self.payment_gateway,
            notification_gateway=self.notification_gateway,
        )
        return use_case.execute(data)
