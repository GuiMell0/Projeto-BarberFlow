from dataclasses import dataclass
from datetime import date, time
from decimal import Decimal


@dataclass(frozen=True)
class ScheduleAppointmentInput:
    customer_id: int
    service_slug: str
    barber_id: int
    appointment_date: date
    appointment_time: time
    payment_method: str
    notes: str = ""


@dataclass(frozen=True)
class PaymentOutput:
    status: str
    reference: str


@dataclass(frozen=True)
class ServiceCardOutput:
    id: int
    name: str
    slug: str
    description: str
    price: Decimal
    duration_minutes: int
    icon: str
