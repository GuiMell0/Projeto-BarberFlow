from datetime import date, time
from decimal import Decimal

from .entities import AppointmentDraft, ServiceEntity


class AppointmentFactory:
    """Factory Method: centraliza a criação de agendamentos válidos."""

    def create_draft(
        self,
        *,
        customer_id: int,
        service: ServiceEntity,
        barber_id: int,
        appointment_date: date,
        appointment_time: time,
        payment_method: str,
        notes: str = "",
    ) -> AppointmentDraft:
        total_price = Decimal(service.price).quantize(Decimal("0.01"))
        return AppointmentDraft(
            customer_id=customer_id,
            service_id=service.id,
            barber_id=barber_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            payment_method=payment_method,
            total_price=total_price,
            notes=notes.strip(),
        )
