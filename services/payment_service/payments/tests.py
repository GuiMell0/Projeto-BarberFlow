import json
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from payments.domain.strategies import PaymentProcessor, PaymentStrategyFactory
from payments.models import PaymentLog


class PaymentStrategyTests(TestCase):
    def test_pix_payment_is_paid(self):
        result = PaymentProcessor().process(amount=Decimal("45.00"), method="pix", customer_id=1)
        self.assertEqual(result.status, "paid")
        self.assertTrue(result.reference.startswith("PIX-"))

    def test_credit_payment_is_paid(self):
        result = PaymentProcessor().process(amount=Decimal("45.00"), method="credit", customer_id=1)
        self.assertEqual(result.status, "paid")
        self.assertTrue(result.reference.startswith("CARD-"))

    def test_shop_payment_waits_local_payment(self):
        result = PaymentProcessor().process(amount=Decimal("45.00"), method="shop", customer_id=1)
        self.assertEqual(result.status, "waiting_local_payment")

    def test_invalid_method_raises_error(self):
        with self.assertRaises(ValueError):
            PaymentStrategyFactory().get_strategy("boleto")


class PaymentViewTests(TestCase):
    def test_process_payment_endpoint(self):
        response = self.client.post(
            reverse("process_payment"),
            data=json.dumps({"amount": "45.00", "method": "pix", "customer_id": 1}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(PaymentLog.objects.count(), 1)
