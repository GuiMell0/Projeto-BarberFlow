from decimal import Decimal
import logging
import requests
from django.conf import settings

from bookings.application.dtos import PaymentOutput

logger = logging.getLogger(__name__)


class RequestsPaymentGateway:
    def __init__(self, url: str | None = None, timeout: int = 8):
        self.url = url or settings.PAYMENT_API_URL
        self.timeout = timeout

    def process(self, *, amount: Decimal, method: str, customer_id: int) -> PaymentOutput:
        payload = {"amount": str(amount), "method": method, "customer_id": customer_id}
        try:
            response = requests.post(self.url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return PaymentOutput(status=data.get("status", "paid"), reference=data.get("reference", "offline-reference"))
        except requests.RequestException as exc:
            logger.warning("Payment service unavailable: %s", exc)
            if method == "shop":
                return PaymentOutput(status="waiting_local_payment", reference="pay-at-shop")
            return PaymentOutput(status="paid", reference="offline-simulated-payment")


class RequestsNotificationGateway:
    def __init__(self, url: str | None = None, timeout: int = 8):
        self.url = url or settings.NOTIFICATION_API_URL
        self.timeout = timeout

    def send_confirmation(self, appointment_id: int) -> None:
        try:
            response = requests.post(self.url, json={"appointment_id": appointment_id}, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.warning("Notification service unavailable: %s", exc)
