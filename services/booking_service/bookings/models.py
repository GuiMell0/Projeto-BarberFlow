from django.conf import settings
from django.db import models
from django.db.models import Q


class ServiceCatalog(models.Model):
    name = models.CharField("nome", max_length=80)
    slug = models.SlugField("slug", unique=True)
    description = models.TextField("descrição")
    price = models.DecimalField("preço", max_digits=8, decimal_places=2)
    duration_minutes = models.PositiveIntegerField("duração em minutos", default=30)
    icon = models.CharField(
    "ícone",
    max_length=120,
    default="bookings/img/icons/hair-cut.png"
)
    is_active = models.BooleanField("ativo", default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "serviço"
        verbose_name_plural = "serviços"

    def __str__(self):
        return self.name


class Barber(models.Model):
    name = models.CharField("nome", max_length=80)
    bio = models.CharField("bio", max_length=160, blank=True)
    avatar_initials = models.CharField("iniciais", max_length=4, default="BF")
    is_active = models.BooleanField("ativo", default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "barbeiro"
        verbose_name_plural = "barbeiros"

    def __str__(self):
        return self.name


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendente"
        PAID = "paid", "Pago"
        CONFIRMED = "confirmed", "Confirmado"
        CANCELLED = "cancelled", "Cancelado"

    class PaymentMethod(models.TextChoices):
        PIX = "pix", "Pix"
        CREDIT = "credit", "Cartão"
        SHOP = "shop", "Pagar no local"

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments")
    service = models.ForeignKey(ServiceCatalog, on_delete=models.PROTECT, related_name="appointments")
    barber = models.ForeignKey(Barber, on_delete=models.PROTECT, related_name="appointments")
    appointment_date = models.DateField("data")
    appointment_time = models.TimeField("horário")
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_method = models.CharField("método de pagamento", max_length=20, choices=PaymentMethod.choices)
    payment_status = models.CharField("status do pagamento", max_length=30, default="waiting")
    payment_reference = models.CharField("referência do pagamento", max_length=80, blank=True)
    total_price = models.DecimalField("valor total", max_digits=8, decimal_places=2)
    notes = models.CharField("observações", max_length=180, blank=True)
    created_at = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ["-appointment_date", "-appointment_time"]
        verbose_name = "agendamento"
        verbose_name_plural = "agendamentos"
        constraints = [
            models.UniqueConstraint(
                fields=["barber", "appointment_date", "appointment_time"],
                condition=Q(status__in=["pending", "paid", "confirmed"]),
                name="unique_active_slot_per_barber",
            )
        ]

    def __str__(self):
        return f"{self.customer} - {self.service} - {self.appointment_date} {self.appointment_time}"
