from django.contrib import admin

from .models import Destino, Historial, Perfil, Reserva, Viaje


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("usuario", "rol", "telefono")
    list_filter = ("rol",)


@admin.register(Destino)
class DestinoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "pais", "activo")
    list_filter = ("activo", "pais")
    search_fields = ("nombre", "pais")


@admin.register(Viaje)
class ViajeAdmin(admin.ModelAdmin):
    list_display = ("titulo", "destino", "fecha_salida", "fecha_regreso", "precio", "cupos_totales")
    list_filter = ("destino", "fecha_salida")
    search_fields = ("titulo", "destino__nombre")


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "viaje", "cantidad_pasajeros", "estado", "fecha_creacion")
    list_filter = ("estado", "viaje__destino")
    search_fields = ("usuario__username", "viaje__titulo")


@admin.register(Historial)
class HistorialAdmin(admin.ModelAdmin):
    list_display = ("fecha_hora", "usuario", "accion", "descripcion")
    list_filter = ("accion",)
    readonly_fields = ("usuario", "accion", "descripcion", "fecha_hora")
