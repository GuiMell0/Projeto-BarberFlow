# Generated manually for the BarberFlow academic project.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.db.models import Q


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Barber",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80, verbose_name="nome")),
                ("bio", models.CharField(blank=True, max_length=160, verbose_name="bio")),
                ("avatar_initials", models.CharField(default="BF", max_length=4, verbose_name="iniciais")),
                ("is_active", models.BooleanField(default=True, verbose_name="ativo")),
            ],
            options={"verbose_name": "barbeiro", "verbose_name_plural": "barbeiros", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="ServiceCatalog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80, verbose_name="nome")),
                ("slug", models.SlugField(unique=True, verbose_name="slug")),
                ("description", models.TextField(verbose_name="descrição")),
                ("price", models.DecimalField(decimal_places=2, max_digits=8, verbose_name="preço")),
                ("duration_minutes", models.PositiveIntegerField(default=30, verbose_name="duração em minutos")),
                ("icon", models.CharField(default="✂", max_length=10, verbose_name="ícone")),
                ("is_active", models.BooleanField(default=True, verbose_name="ativo")),
            ],
            options={"verbose_name": "serviço", "verbose_name_plural": "serviços", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Appointment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("appointment_date", models.DateField(verbose_name="data")),
                ("appointment_time", models.TimeField(verbose_name="horário")),
                ("status", models.CharField(choices=[("pending", "Pendente"), ("paid", "Pago"), ("confirmed", "Confirmado"), ("cancelled", "Cancelado")], default="pending", max_length=20, verbose_name="status")),
                ("payment_method", models.CharField(choices=[("pix", "Pix"), ("credit", "Cartão"), ("shop", "Pagar no local")], max_length=20, verbose_name="método de pagamento")),
                ("payment_status", models.CharField(default="waiting", max_length=30, verbose_name="status do pagamento")),
                ("payment_reference", models.CharField(blank=True, max_length=80, verbose_name="referência do pagamento")),
                ("total_price", models.DecimalField(decimal_places=2, max_digits=8, verbose_name="valor total")),
                ("notes", models.CharField(blank=True, max_length=180, verbose_name="observações")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="criado em")),
                ("barber", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="bookings.barber")),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="appointments", to=settings.AUTH_USER_MODEL)),
                ("service", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="bookings.servicecatalog")),
            ],
            options={"verbose_name": "agendamento", "verbose_name_plural": "agendamentos", "ordering": ["-appointment_date", "-appointment_time"]},
        ),
        migrations.AddConstraint(
            model_name="appointment",
            constraint=models.UniqueConstraint(condition=Q(("status__in", ["pending", "paid", "confirmed"])), fields=("barber", "appointment_date", "appointment_time"), name="unique_active_slot_per_barber"),
        ),
    ]
