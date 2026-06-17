from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from bookings.models import Barber, ServiceCatalog


class Command(BaseCommand):
    help = "Cria usuários, barbeiros e serviços de demonstração."

    def handle(self, *args, **options):
        User = get_user_model()
        guilherme, created = User.objects.get_or_create(username="guilherme")
        guilherme.first_name = "Guilherme"
        guilherme.email = "guilherme@example.com"
        if created:
            guilherme.set_password("barberflow123")
        guilherme.save()

        admin, created = User.objects.get_or_create(username="admin")
        admin.email = "admin@example.com"
        admin.is_staff = True
        admin.is_superuser = True
        if created:
            admin.set_password("admin123")
        admin.save()

        services = [
            {"name": "Corte de Cabelo", "slug": "hair-cut", "description": "Corte masculino com acabamento alinhado.", "price": "40.00", "duration_minutes": 40, "icon": "bookings/img/icons/hair-cut.png"},
            {"name": "Barba", "slug": "shaving", "description": "Barba desenhada.", "price": "30.00", "duration_minutes": 30, "icon": "bookings/img/icons/shaving.png"},
            {"name": "Sobrancelha", "slug": "eyebrows", "description": "Design profissional de sobrancelhas.", "price": "25.00", "duration_minutes": 25, "icon": "bookings/img/icons/eyebrows.png"},
            {"name": "Coloração", "slug": "hair-coloring", "description": "Coloração e tonalização com acabamento.", "price": "80.00", "duration_minutes": 70, "icon": "bookings/img/icons/hair-coloring.png"},
        ]
        for service in services:
            ServiceCatalog.objects.update_or_create(slug=service["slug"], defaults=service)

        barbers = [
            {"name": "Hugo M.", "bio": "Especialista em design de sobrancelhas e coloração", "avatar_initials": "HM"},
            {"name": "Gabriel Soares", "bio": "Especialista em cortes clássicos", "avatar_initials": "GS"},
            {"name": "Luiz Inácio", "bio": "Fade, barba e acabamento", "avatar_initials": "LI"},
        ]
        for barber in barbers:
            Barber.objects.update_or_create(name=barber["name"], defaults=barber)

        self.stdout.write(self.style.SUCCESS("Dados demo criados com sucesso."))
