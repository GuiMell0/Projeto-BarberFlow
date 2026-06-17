from decimal import Decimal
from behave import when, then
from payments.domain.strategies import PaymentProcessor


@when('processo um pagamento de "{amount}" via "{method}"')
def step_process_payment(context, amount, method):
    context.result = PaymentProcessor().process(amount=Decimal(amount), method=method, customer_id=1)


@then('o status do pagamento deve ser "{status}"')
def step_status(context, status):
    assert context.result.status == status
