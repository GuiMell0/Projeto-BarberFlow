from django.db import models


class NotificationLog(models.Model):
    appointment_id = models.IntegerField()
    channel = models.CharField(max_length=30)
    message = models.CharField(max_length=220)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.channel} - appointment {self.appointment_id}"
