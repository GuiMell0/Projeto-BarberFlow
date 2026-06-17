from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class AppointmentNotificationEvent:
    appointment_id: int


class Observer(ABC):
    @abstractmethod
    def update(self, event: AppointmentNotificationEvent) -> str:
        raise NotImplementedError


class Subject:
    def __init__(self):
        self._observers: list[Observer] = []

    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)

    def notify(self, event: AppointmentNotificationEvent) -> list[str]:
        return [observer.update(event) for observer in self._observers]


class EmailObserver(Observer):
    def update(self, event: AppointmentNotificationEvent) -> str:
        return f"E-mail simulado enviado para o agendamento {event.appointment_id}."


class LogObserver(Observer):
    def update(self, event: AppointmentNotificationEvent) -> str:
        return f"Log interno criado para o agendamento {event.appointment_id}."


class AuditObserver(Observer):
    def update(self, event: AppointmentNotificationEvent) -> str:
        return f"Auditoria registrada para o agendamento {event.appointment_id}."
