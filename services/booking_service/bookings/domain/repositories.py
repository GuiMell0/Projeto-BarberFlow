from abc import ABC, abstractmethod
from datetime import date, time
from typing import Iterable

from .entities import AppointmentDraft, AppointmentResult, BarberEntity, ServiceEntity


class CatalogReadRepository(ABC):
    @abstractmethod
    def list_active_services(self) -> Iterable[ServiceEntity]:
        raise NotImplementedError

    @abstractmethod
    def get_service_by_slug(self, slug: str) -> ServiceEntity:
        raise NotImplementedError


class BarberReadRepository(ABC):
    @abstractmethod
    def list_active_barbers(self) -> Iterable[BarberEntity]:
        raise NotImplementedError


class AppointmentReadRepository(ABC):
    @abstractmethod
    def has_conflict(self, barber_id: int, appointment_date: date, appointment_time: time) -> bool:
        raise NotImplementedError


class AppointmentWriteRepository(ABC):
    @abstractmethod
    def create(self, draft: AppointmentDraft, payment_status: str, payment_reference: str, status: str) -> AppointmentResult:
        raise NotImplementedError
