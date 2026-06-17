from dataclasses import dataclass
from datetime import date, time
from decimal import Decimal


@dataclass(frozen=True)
class ServiceEntity:
    id: int
    name: str
    slug: str
    description: str
    price: Decimal
    duration_minutes: int
    icon: str


@dataclass(frozen=True)
class BarberEntity:
    id: int
    name: str
    bio: str
    avatar_initials: str


@dataclass(frozen=True)
class AppointmentDraft:
    customer_id: int
    service_id: int
    barber_id: int
    appointment_date: date
    appointment_time: time
    payment_method: str
    total_price: Decimal
    notes: str = ""


@dataclass(frozen=True)
class AppointmentResult:
    appointment_id: int
    status: str
    payment_status: str
    payment_reference: str
