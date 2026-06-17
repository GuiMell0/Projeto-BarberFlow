from datetime import date, time, timedelta
from decimal import Decimal

from behave import given, when, then

from bookings.application.dtos import PaymentOutput, ScheduleAppointmentInput
from bookings.application.use_cases import CreateAppointmentUseCase
from bookings.domain.entities import AppointmentResult, ServiceEntity


class FakeCatalogRepository:
    def __init__(self, service):
        self.service = service

    def list_active_services(self):
        return [self.service]

    def get_service_by_slug(self, slug):
        return self.service


class FakeAppointmentRepository:
    def __init__(self, conflict):
        self.conflict = conflict

    def has_conflict(self, barber_id, appointment_date, appointment_time):
        return self.conflict

    def create(self, draft, payment_status, payment_reference, status):
        return AppointmentResult(1, status, payment_status, payment_reference)


class FakePaymentGateway:
    def process(self, *, amount, method, customer_id):
        return PaymentOutput("paid", "bdd-payment")


class FakeNotificationGateway:
    def send_confirmation(self, appointment_id):
        pass


@given('que existe o serviço "{name}" custando "{price}"')
def step_service_exists(context, name, price):
    context.service = ServiceEntity(1, name, "hair-cut", "Corte masculino", Decimal(price), 40, "✂")


@given("o horário escolhido está disponível")
def step_slot_available(context):
    context.conflict = False


@given("o horário escolhido já está reservado")
def step_slot_reserved(context):
    context.conflict = True


@when('o cliente confirma o agendamento via "{method}"')
def step_confirm(context, method):
    repository = FakeAppointmentRepository(context.conflict)
    use_case = CreateAppointmentUseCase(
        catalog_repository=FakeCatalogRepository(context.service),
        appointment_reader=repository,
        appointment_writer=repository,
        payment_gateway=FakePaymentGateway(),
        notification_gateway=FakeNotificationGateway(),
    )
    try:
        context.result = use_case.execute(
            ScheduleAppointmentInput(
                customer_id=1,
                service_slug="hair-cut",
                barber_id=1,
                appointment_date=date.today() + timedelta(days=1),
                appointment_time=time(10, 0),
                payment_method=method,
            )
        )
        context.error = None
    except ValueError as error:
        context.result = None
        context.error = str(error)


@when('o cliente tenta confirmar o agendamento via "{method}"')
def step_try_confirm(context, method):
    step_confirm(context, method)


@then('o agendamento deve ficar com status "{status}"')
def step_status(context, status):
    assert context.result.status == status


@then("o sistema deve informar conflito de horário")
def step_conflict(context):
    assert "horário" in context.error.lower()
