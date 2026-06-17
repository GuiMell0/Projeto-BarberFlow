from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from uuid import uuid4


@dataclass(frozen=True)
class PaymentResult:
    status: str
    reference: str


class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount: Decimal, customer_id: int) -> PaymentResult:
        raise NotImplementedError


class PixPaymentStrategy(PaymentStrategy):
    def pay(self, amount: Decimal, customer_id: int) -> PaymentResult:
        return PaymentResult(status="paid", reference=f"PIX-{uuid4().hex[:10].upper()}")


class CreditCardPaymentStrategy(PaymentStrategy):
    def pay(self, amount: Decimal, customer_id: int) -> PaymentResult:
        return PaymentResult(status="paid", reference=f"CARD-{uuid4().hex[:10].upper()}")


class PayAtShopStrategy(PaymentStrategy):
    def pay(self, amount: Decimal, customer_id: int) -> PaymentResult:
        return PaymentResult(status="waiting_local_payment", reference=f"SHOP-{uuid4().hex[:10].upper()}")


class PaymentStrategyFactory:
    strategies = {
        "pix": PixPaymentStrategy,
        "credit": CreditCardPaymentStrategy,
        "shop": PayAtShopStrategy,
    }

    def get_strategy(self, method: str) -> PaymentStrategy:
        strategy_class = self.strategies.get(method)
        if not strategy_class:
            raise ValueError("Método de pagamento não suportado.")
        return strategy_class()


class PaymentProcessor:
    def __init__(self, strategy_factory: PaymentStrategyFactory | None = None):
        self.strategy_factory = strategy_factory or PaymentStrategyFactory()

    def process(self, *, amount: Decimal, method: str, customer_id: int) -> PaymentResult:
        strategy = self.strategy_factory.get_strategy(method)
        return strategy.pay(amount, customer_id)
