from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import generics, serializers
from rest_framework.exceptions import ValidationError as DRFValidationError

from .models import Historial, Reserva
from .permisos import es_gestor


class ReservaSerializer(serializers.ModelSerializer):
    usuario = serializers.CharField(source="usuario.username", read_only=True)
    viaje_titulo = serializers.CharField(source="viaje.titulo", read_only=True)

    class Meta:
        model = Reserva
        fields = ["id", "usuario", "viaje", "viaje_titulo", "cantidad_pasajeros",
                  "estado", "fecha_creacion"]
        read_only_fields = ["estado", "fecha_creacion"]

    def validate(self, attrs):
        # Reutiliza las mismas reglas de negocio del modelo (cupos, duplicados, fechas).
        instancia = Reserva(
            usuario=self.context["request"].user,
            viaje=attrs["viaje"],
            cantidad_pasajeros=attrs.get("cantidad_pasajeros", 1),
        )
        try:
            instancia.clean()
        except DjangoValidationError as error:
            raise DRFValidationError(error.messages)
        return attrs

    def create(self, validated_data):
        usuario = self.context["request"].user
        reserva = Reserva.objects.create(usuario=usuario, **validated_data)
        Historial.objects.create(usuario=usuario, accion=Historial.CREACION,
                                 descripcion=f"Reserva creada por API: #{reserva.pk}")
        return reserva


class ReservaListaAPI(generics.ListCreateAPIView):
    """GET: lista reservas (las propias, o todas si es gestor). POST: crea una reserva."""
    serializer_class = ReservaSerializer

    def get_queryset(self):
        qs = Reserva.objects.select_related("viaje", "usuario").order_by("-fecha_creacion")
        if es_gestor(self.request.user):
            return qs
        return qs.filter(usuario=self.request.user)
