from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from gestion.models import Destino, Perfil, Reserva, Viaje

PASSWORD_PRUEBA = "Prueba12345"


class Command(BaseCommand):
    help = "Carga usuarios de prueba (uno por rol), destinos, viajes y reservas de ejemplo."

    def handle(self, *args, **options):
        usuarios = [
            ("admin_prueba", Perfil.ADMINISTRADOR),
            ("agente_prueba", Perfil.AGENTE),
            ("cliente_prueba", Perfil.CLIENTE),
        ]
        for username, rol in usuarios:
            usuario, creado = User.objects.get_or_create(
                username=username, defaults={"email": f"{username}@example.com"}
            )
            if creado:
                usuario.set_password(PASSWORD_PRUEBA)
                usuario.save()
            Perfil.objects.update_or_create(usuario=usuario, defaults={"rol": rol})

        destinos = [
            ("Patagonia", "Chile", "Glaciares, fiordos y trekking."),
            ("Atacama", "Chile", "Desierto, cielos estrellados y lagunas altiplánicas."),
            ("Cusco", "Perú", "Historia inca y el Valle Sagrado."),
        ]
        hoy = timezone.localdate()
        for nombre, pais, descripcion in destinos:
            destino, _ = Destino.objects.get_or_create(
                nombre=nombre, defaults={"pais": pais, "descripcion": descripcion}
            )
            for i, dias in enumerate([30, 60], start=1):
                Viaje.objects.get_or_create(
                    destino=destino,
                    titulo=f"{nombre} - salida {i}",
                    defaults={
                        "fecha_salida": hoy + timedelta(days=dias),
                        "fecha_regreso": hoy + timedelta(days=dias + 5),
                        "precio": 450000 + i * 50000,
                        "cupos_totales": 12,
                    },
                )

        cliente = User.objects.get(username="cliente_prueba")
        viaje = Viaje.objects.filter(titulo__endswith="salida 1").first()
        if viaje and not Reserva.objects.filter(usuario=cliente, viaje=viaje).exists():
            Reserva.objects.create(usuario=cliente, viaje=viaje,
                                   cantidad_pasajeros=2, estado=Reserva.CONFIRMADA)

        self.stdout.write(self.style.SUCCESS("Datos de prueba cargados."))
        self.stdout.write(f"Usuarios: admin_prueba, agente_prueba, cliente_prueba (clave: {PASSWORD_PRUEBA})")
