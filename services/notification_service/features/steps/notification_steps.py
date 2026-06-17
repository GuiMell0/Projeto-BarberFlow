from behave import when, then
from notifications.domain.observers import AppointmentNotificationEvent, AuditObserver, EmailObserver, LogObserver, Subject


@when("disparo a notificação do agendamento {appointment_id:d}")
def step_send_notification(context, appointment_id):
    subject = Subject()
    subject.attach(EmailObserver())
    subject.attach(LogObserver())
    subject.attach(AuditObserver())
    context.messages = subject.notify(AppointmentNotificationEvent(appointment_id=appointment_id))


@then("devem existir {quantity:d} mensagens de confirmação")
def step_message_count(context, quantity):
    assert len(context.messages) == quantity
