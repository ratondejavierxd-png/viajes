from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum
from django.utils import timezone


class Perfil(models.Model):
    ADMINISTRADOR = "administrador"
    AGENTE = "agente"
    CLIENTE = "cliente"
    ROLES = [
        (ADMINISTRADOR, "Administrador"),
        (AGENTE, "Agente de viajes"),
        (CLIENTE, "Cliente"),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil"
    )
    rol = models.CharField(max_length=20, choices=ROLES, default=CLIENTE)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.usuario} ({self.get_rol_display()})"


class Destino(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    pais = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre}, {self.pais}"


class Viaje(models.Model):
    destino = models.ForeignKey(Destino, on_delete=models.PROTECT, related_name="viajes")
    titulo = models.CharField(max_length=150)
    fecha_salida = models.DateField()
    fecha_regreso = models.DateField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    cupos_totales = models.PositiveIntegerField()

    class Meta:
        ordering = ["fecha_salida"]

    def __str__(self):
        return f"{self.titulo} ({self.destino.nombre})"

    def clean(self):
        errors = {}
        if self.fecha_salida and self.fecha_regreso and self.fecha_regreso < self.fecha_salida:
            errors["fecha_regreso"] = "La fecha de regreso no puede ser anterior a la de salida."
        if self.pk is None and self.fecha_salida and self.fecha_salida < timezone.localdate():
            errors["fecha_salida"] = "La fecha de salida no puede estar en el pasado."
        if errors:
            raise ValidationError(errors)

    def cupos_ocupados(self, excluir_reserva_pk=None):
        qs = self.reservas.filter(estado__in=Reserva.ESTADOS_ACTIVOS)
        if excluir_reserva_pk:
            qs = qs.exclude(pk=excluir_reserva_pk)
        return qs.aggregate(total=Sum("cantidad_pasajeros"))["total"] or 0

    def cupos_disponibles(self):
        return self.cupos_totales - self.cupos_ocupados()


class Reserva(models.Model):
    PENDIENTE = "pendiente"
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"
    ESTADOS = [
        (PENDIENTE, "Pendiente"),
        (CONFIRMADA, "Confirmada"),
        (CANCELADA, "Cancelada"),
    ]
    ESTADOS_ACTIVOS = [PENDIENTE, CONFIRMADA]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservas"
    )
    viaje = models.ForeignKey(Viaje, on_delete=models.PROTECT, related_name="reservas")
    cantidad_pasajeros = models.PositiveIntegerField(default=1)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=PENDIENTE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Reserva #{self.pk} - {self.usuario} - {self.viaje}"

    def clean(self):
        if self.cantidad_pasajeros is None or self.cantidad_pasajeros < 1:
            raise ValidationError({"cantidad_pasajeros": "Debe reservar al menos un pasajero."})
        if self.viaje_id is None or self.estado == self.CANCELADA:
            return

        # Regla 1: no se reserva un viaje que ya partió.
        if self.pk is None and self.viaje.fecha_salida < timezone.localdate():
            raise ValidationError("No se puede reservar un viaje que ya partió.")

        # Regla 2: no se superan los cupos disponibles.
        ocupados = self.viaje.cupos_ocupados(excluir_reserva_pk=self.pk)
        if ocupados + self.cantidad_pasajeros > self.viaje.cupos_totales:
            restantes = self.viaje.cupos_totales - ocupados
            raise ValidationError(
                f"Solo quedan {restantes} cupo(s) disponibles para este viaje."
            )

        # Regla 3: un usuario no puede tener dos reservas activas para el mismo viaje.
        duplicada = (
            Reserva.objects.filter(
                usuario=self.usuario, viaje=self.viaje, estado__in=self.ESTADOS_ACTIVOS
            )
            .exclude(pk=self.pk)
            .exists()
        )
        if duplicada:
            raise ValidationError("Ya tienes una reserva activa para este viaje.")


class Historial(models.Model):
    CREACION = "creacion"
    MODIFICACION = "modificacion"
    CAMBIO_ESTADO = "cambio_estado"
    ELIMINACION = "eliminacion"
    ACCIONES = [
        (CREACION, "Creación"),
        (MODIFICACION, "Modificación"),
        (CAMBIO_ESTADO, "Cambio de estado"),
        (ELIMINACION, "Eliminación"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="historial",
    )
    accion = models.CharField(max_length=20, choices=ACCIONES)
    descripcion = models.CharField(max_length=255)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_hora"]
        verbose_name_plural = "historial"

    def __str__(self):
        return f"{self.fecha_hora:%d/%m/%Y %H:%M} - {self.get_accion_display()}: {self.descripcion}"
