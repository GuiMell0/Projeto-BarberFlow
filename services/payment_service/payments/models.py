from django.db import models


class PaymentLog(models.Model):
    method = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    customer_id = models.IntegerField()
    status = models.CharField(max_length=30)
    reference = models.CharField(max_length=80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.method} - {self.status} - {self.amount}"
