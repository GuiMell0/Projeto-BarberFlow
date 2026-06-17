import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .domain.observers import AppointmentNotificationEvent, AuditObserver, EmailObserver, LogObserver, Subject
from .models import NotificationLog


@csrf_exempt
@require_POST
def send_notification(request):
    try:
        payload = json.loads(request.body or "{}")
        appointment_id = int(payload.get("appointment_id"))
    except (json.JSONDecodeError, TypeError, ValueError):
        return JsonResponse({"error": "Payload inválido."}, status=400)

    subject = Subject()
    subject.attach(EmailObserver())
    subject.attach(LogObserver())
    subject.attach(AuditObserver())

    event = AppointmentNotificationEvent(appointment_id=appointment_id)
    messages = subject.notify(event)

    for message in messages:
        channel = message.split()[0].lower().replace("-", "")
        NotificationLog.objects.create(appointment_id=appointment_id, channel=channel, message=message)

    return JsonResponse({"status": "sent", "messages": messages})
