from datetime import date, datetime, time


class BookingPolicy:
    """Regras de negócio puras para validação de agendamento."""

    def ensure_slot_is_not_in_the_past(self, appointment_date: date, appointment_time: time) -> None:
        selected_datetime = datetime.combine(appointment_date, appointment_time)
        if selected_datetime <= datetime.now():
            raise ValueError("Não é possível agendar horários no passado.")

    def ensure_slot_is_available(self, has_conflict: bool) -> None:
        if has_conflict:
            raise ValueError("Esse horário já foi reservado para o barbeiro escolhido.")

    def ensure_payment_method_is_supported(self, payment_method: str) -> None:
        supported_methods = {"pix", "credit", "shop"}
        if payment_method not in supported_methods:
            raise ValueError("Método de pagamento inválido.")
