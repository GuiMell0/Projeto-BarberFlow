from abc import ABC, abstractmethod


class AppointmentState(ABC):
    name: str

    @abstractmethod
    def pay(self) -> "AppointmentState":
        raise NotImplementedError

    @abstractmethod
    def confirm(self) -> "AppointmentState":
        raise NotImplementedError

    @abstractmethod
    def cancel(self) -> "AppointmentState":
        raise NotImplementedError


class PendingState(AppointmentState):
    name = "pending"

    def pay(self) -> AppointmentState:
        return PaidState()

    def confirm(self) -> AppointmentState:
        return ConfirmedState()

    def cancel(self) -> AppointmentState:
        return CancelledState()


class PaidState(AppointmentState):
    name = "paid"

    def pay(self) -> AppointmentState:
        return self

    def confirm(self) -> AppointmentState:
        return ConfirmedState()

    def cancel(self) -> AppointmentState:
        return CancelledState()


class ConfirmedState(AppointmentState):
    name = "confirmed"

    def pay(self) -> AppointmentState:
        return self

    def confirm(self) -> AppointmentState:
        return self

    def cancel(self) -> AppointmentState:
        return CancelledState()


class CancelledState(AppointmentState):
    name = "cancelled"

    def pay(self) -> AppointmentState:
        raise ValueError("Agendamento cancelado não pode receber pagamento.")

    def confirm(self) -> AppointmentState:
        raise ValueError("Agendamento cancelado não pode ser confirmado.")

    def cancel(self) -> AppointmentState:
        return self
