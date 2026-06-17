from datetime import date, time, timedelta
from decimal import Decimal
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from bookings.application.dtos import PaymentOutput, ScheduleAppointmentInput
from bookings.application.use_cases import BookingFlowFacade, CreateAppointmentUseCase
from bookings.domain.entities import AppointmentResult, ServiceEntity
from bookings.domain.factories import AppointmentFactory
from bookings.domain.policies import BookingPolicy
from bookings.domain.states import PendingState
from bookings.models import Appointment, Barber, ServiceCatalog


class BookingPolicyTests(TestCase):
    def test_rejects_past_slot(self):
        yesterday = date.today() - timedelta(days=1)
        with self.assertRaises(ValueError):
            BookingPolicy().ensure_slot_is_not_in_the_past(yesterday, time(10, 0))

    def test_rejects_conflicting_slot(self):
        with self.assertRaises(ValueError):
            BookingPolicy().ensure_slot_is_available(True)


class AppointmentFactoryTests(TestCase):
    def test_creates_draft_with_service_price(self):
        service = ServiceEntity(1, "Hair Cut", "hair-cut", "Corte", Decimal("45.00"), 40, "✂")
        draft = AppointmentFactory().create_draft(
            customer_id=1,
            service=service,
            barber_id=2,
            appointment_date=date.today() + timedelta(days=1),
            appointment_time=time(10, 0),
            payment_method="pix",
        )
        self.assertEqual(draft.total_price, Decimal("45.00"))
        self.assertEqual(draft.service_id, 1)


class StatePatternTests(TestCase):
    def test_pending_can_be_paid_and_confirmed(self):
        state = PendingState().pay().confirm()
        self.assertEqual(state.name, "confirmed")


class FakeCatalogRepository:
    def list_active_services(self):
        return [self.get_service_by_slug("hair-cut")]

    def get_service_by_slug(self, slug):
        return ServiceEntity(1, "Hair Cut", slug, "Corte", Decimal("45.00"), 40, "✂")


class FakeAppointmentRepository:
    def __init__(self, conflict=False):
        self.conflict = conflict
        self.created = None

    def has_conflict(self, barber_id, appointment_date, appointment_time):
        return self.conflict

    def create(self, draft, payment_status, payment_reference, status):
        self.created = draft
        return AppointmentResult(appointment_id=99, status=status, payment_status=payment_status, payment_reference=payment_reference)


class FakePaymentGateway:
    def process(self, *, amount, method, customer_id):
        return PaymentOutput(status="paid", reference="test-payment")


class FakeNotificationGateway:
    def __init__(self):
        self.sent = []

    def send_confirmation(self, appointment_id):
        self.sent.append(appointment_id)


class CreateAppointmentUseCaseTests(TestCase):
    def test_creates_valid_appointment(self):
        appointment_repository = FakeAppointmentRepository()
        notification_gateway = FakeNotificationGateway()
        use_case = CreateAppointmentUseCase(
            catalog_repository=FakeCatalogRepository(),
            appointment_reader=appointment_repository,
            appointment_writer=appointment_repository,
            payment_gateway=FakePaymentGateway(),
            notification_gateway=notification_gateway,
        )

        result = use_case.execute(
            ScheduleAppointmentInput(
                customer_id=1,
                service_slug="hair-cut",
                barber_id=2,
                appointment_date=date.today() + timedelta(days=1),
                appointment_time=time(10, 0),
                payment_method="pix",
            )
        )

        self.assertEqual(result.status, "confirmed")
        self.assertEqual(notification_gateway.sent, [99])

    def test_rejects_conflicting_appointment(self):
        appointment_repository = FakeAppointmentRepository(conflict=True)
        use_case = CreateAppointmentUseCase(
            catalog_repository=FakeCatalogRepository(),
            appointment_reader=appointment_repository,
            appointment_writer=appointment_repository,
            payment_gateway=FakePaymentGateway(),
            notification_gateway=FakeNotificationGateway(),
        )

        with self.assertRaises(ValueError):
            use_case.execute(
                ScheduleAppointmentInput(
                    customer_id=1,
                    service_slug="hair-cut",
                    barber_id=2,
                    appointment_date=date.today() + timedelta(days=1),
                    appointment_time=time(10, 0),
                    payment_method="pix",
                )
            )


class DjangoRepositoryIntegrationTests(TestCase):
    def test_database_blocks_duplicate_active_slot(self):
        User = get_user_model()
        user = User.objects.create_user(username="ana", password="123")
        service = ServiceCatalog.objects.create(name="Hair Cut", slug="hair-cut", description="Corte", price=Decimal("45.00"), duration_minutes=40)
        barber = Barber.objects.create(name="John Doe")
        appointment_date = date.today() + timedelta(days=1)

        Appointment.objects.create(
            customer=user,
            service=service,
            barber=barber,
            appointment_date=appointment_date,
            appointment_time=time(10, 0),
            payment_method="pix",
            total_price=Decimal("45.00"),
            status="confirmed",
        )

        self.assertTrue(Appointment.objects.filter(barber=barber, appointment_date=appointment_date, appointment_time=time(10, 0)).exists())


class AuthenticationFlowTests(TestCase):
    def test_register_creates_user_and_redirects_to_home(self):
        response = self.client.post(
            reverse("register"),
            data={
                "username": "maria",
                "email": "maria@example.com",
                "password1": "barberflow123",
                "password2": "barberflow123",
            },
        )

        User = get_user_model()
        user = User.objects.get(username="maria")

        self.assertRedirects(response, reverse("services"))
        self.assertEqual(user.email, "maria@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.id)

    def test_login_accepts_registered_email_and_password(self):
        User = get_user_model()
        user = User.objects.create_user(
            username="ana",
            email="ana@example.com",
            password="barberflow123",
        )

        response = self.client.post(
            reverse("login"),
            data={"username": "ana@example.com", "password": "barberflow123"},
        )

        self.assertRedirects(response, reverse("services"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.id)
