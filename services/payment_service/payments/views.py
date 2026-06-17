import json
from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .domain.strategies import PaymentProcessor
from .models import PaymentLog


@csrf_exempt
@require_POST
def process_payment(request):
    try:
        payload = json.loads(request.body or "{}")
        amount = Decimal(str(payload.get("amount")))
        method = payload.get("method")
        customer_id = int(payload.get("customer_id"))
    except (json.JSONDecodeError, InvalidOperation, TypeError, ValueError):
        return JsonResponse({"error": "Payload inválido."}, status=400)

    try:
        result = PaymentProcessor().process(amount=amount, method=method, customer_id=customer_id)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    PaymentLog.objects.create(method=method, amount=amount, customer_id=customer_id, status=result.status, reference=result.reference)
    return JsonResponse({"status": result.status, "reference": result.reference})
