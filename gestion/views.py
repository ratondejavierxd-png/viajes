import csv

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import ProtectedError, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (DestinoForm, PerfilTelefonoForm, PerfilUsuarioForm, RegistroForm,
                    ReporteForm, ReservaForm, ViajeForm)
from .models import Destino, Historial, Perfil, Reserva, Viaje
from .permisos import es_gestor, requiere

GESTORES = (Perfil.ADMINISTRADOR, Perfil.AGENTE)
SOLO_ADMIN = (Perfil.ADMINISTRADOR,)


def paginar(request, qs):
    return Paginator(qs, 10).get_page(request.GET.get("pagina"))


def registrar(usuario, accion, descripcion):
    Historial.objects.create(usuario=usuario, accion=accion, descripcion=descripcion[:255])


def datos_formulario(request):
    return request.POST if request.method == "POST" else None


# ---------- Registro ----------

def registro(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegistroForm(datos_formulario(request))
    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        registrar(usuario, Historial.CREACION, f"Cuenta creada: {usuario.get_username()}")
        login(request, usuario)
        messages.success(request, "Cuenta creada correctamente. ¡Bienvenido!")
        return redirect("dashboard")
    return render(request, "gestion/registro.html", {"form": form})


# ---------- Panel principal ----------

@login_required
def dashboard(request):
    if es_gestor(request.user):
        reservas = Reserva.objects.all()
    else:
        reservas = Reserva.objects.filter(usuario=request.user)

    conteo = {estado: reservas.filter(estado=estado).count() for estado, _ in Reserva.ESTADOS}
    hoy = timezone.localdate()
    contexto = {
        "total_destinos": Destino.objects.filter(activo=True).count(),
        "viajes_proximos": Viaje.objects.filter(fecha_salida__gte=hoy).count(),
        "reservas_pendientes": conteo[Reserva.PENDIENTE],
        "reservas_confirmadas": conteo[Reserva.CONFIRMADA],
        "grafico": {
            "labels": [etiqueta for _, etiqueta in Reserva.ESTADOS],
            "datos": [conteo[estado] for estado, _ in Reserva.ESTADOS],
        },
        "recientes": reservas.select_related("viaje__destino", "usuario")[:5],
    }
    return render(request, "gestion/dashboard.html", contexto)


# ---------- Destinos ----------

@login_required
def destinos_lista(request):
    qs = Destino.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(nombre__icontains=q) | Q(pais__icontains=q))
    return render(request, "gestion/destinos_lista.html", {"page_obj": paginar(request, qs), "q": q})


@requiere(*GESTORES)
def destino_crear(request):
    form = DestinoForm(datos_formulario(request))
    if request.method == "POST" and form.is_valid():
        destino = form.save()
        registrar(request.user, Historial.CREACION, f"Destino creado: {destino}")
        messages.success(request, "Destino creado correctamente.")
        return redirect("destinos_lista")
    return render(request, "gestion/formulario.html", {
        "form": form, "titulo": "Nuevo destino", "cancelar_url": "destinos_lista",
    })


@requiere(*GESTORES)
def destino_editar(request, pk):
    destino = get_object_or_404(Destino, pk=pk)
    form = DestinoForm(datos_formulario(request), instance=destino)
    if request.method == "POST" and form.is_valid():
        destino = form.save()
        registrar(request.user, Historial.MODIFICACION, f"Destino modificado: {destino}")
        messages.success(request, "Destino actualizado.")
        return redirect("destinos_lista")
    return render(request, "gestion/formulario.html", {
        "form": form, "titulo": "Editar destino", "cancelar_url": "destinos_lista",
    })


@requiere(*SOLO_ADMIN)
def destino_eliminar(request, pk):
    destino = get_object_or_404(Destino, pk=pk)
    if request.method == "POST":
        nombre = str(destino)
        try:
            destino.delete()
        except ProtectedError:
            messages.error(request, "No se puede eliminar el destino porque tiene viajes asociados.")
        else:
            registrar(request.user, Historial.ELIMINACION, f"Destino eliminado: {nombre}")
            messages.success(request, "Destino eliminado.")
        return redirect("destinos_lista")
    return render(request, "gestion/confirmar_eliminar.html", {
        "objeto": destino, "cancelar_url": "destinos_lista", "accion_url": request.path,
    })


# ---------- Viajes ----------

@login_required
def viajes_lista(request):
    qs = Viaje.objects.select_related("destino")
    destino = request.GET.get("destino", "")
    desde = request.GET.get("desde", "")
    if destino:
        qs = qs.filter(destino_id=destino)
    if desde:
        qs = qs.filter(fecha_salida__gte=desde)
    return render(request, "gestion/viajes_lista.html", {
        "page_obj": paginar(request, qs),
        "destinos": Destino.objects.all(),
        "destino_actual": destino,
        "desde": desde,
    })


@requiere(*GESTORES)
def viaje_crear(request):
    form = ViajeForm(datos_formulario(request))
    if request.method == "POST" and form.is_valid():
        viaje = form.save()
        registrar(request.user, Historial.CREACION, f"Viaje creado: {viaje}")
        messages.success(request, "Viaje creado correctamente.")
        return redirect("viajes_lista")
    return render(request, "gestion/formulario.html", {
        "form": form, "titulo": "Nuevo viaje", "cancelar_url": "viajes_lista",
    })


@requiere(*GESTORES)
def viaje_editar(request, pk):
    viaje = get_object_or_404(Viaje, pk=pk)
    form = ViajeForm(datos_formulario(request), instance=viaje)
    if request.method == "POST" and form.is_valid():
        viaje = form.save()
        registrar(request.user, Historial.MODIFICACION, f"Viaje modificado: {viaje}")
        messages.success(request, "Viaje actualizado.")
        return redirect("viajes_lista")
    return render(request, "gestion/formulario.html", {
        "form": form, "titulo": "Editar viaje", "cancelar_url": "viajes_lista",
    })


@requiere(*SOLO_ADMIN)
def viaje_eliminar(request, pk):
    viaje = get_object_or_404(Viaje, pk=pk)
    if request.method == "POST":
        nombre = str(viaje)
        try:
            viaje.delete()
        except ProtectedError:
            messages.error(request, "No se puede eliminar el viaje porque tiene reservas.")
        else:
            registrar(request.user, Historial.ELIMINACION, f"Viaje eliminado: {nombre}")
            messages.success(request, "Viaje eliminado.")
        return redirect("viajes_lista")
    return render(request, "gestion/confirmar_eliminar.html", {
        "objeto": viaje, "cancelar_url": "viajes_lista", "accion_url": request.path,
    })


# ---------- Reservas ----------

def reservas_visibles(user):
    if es_gestor(user):
        return Reserva.objects.all()
    return Reserva.objects.filter(usuario=user)


def enviar_confirmacion(reserva):
    usuario = reserva.usuario
    if not usuario.email:
        return
    send_mail(
        subject=f"Reserva #{reserva.pk} recibida",
        message=(
            f"Hola {usuario.get_username()}, recibimos tu reserva para "
            f"'{reserva.viaje.titulo}' ({reserva.viaje.destino.nombre}) "
            f"por {reserva.cantidad_pasajeros} pasajero(s). Estado: {reserva.get_estado_display()}."
        ),
        from_email=None,
        recipient_list=[usuario.email],
        fail_silently=True,
    )


@login_required
def reservas_lista(request):
    qs = reservas_visibles(request.user).select_related("viaje__destino", "usuario")
    estado = request.GET.get("estado", "")
    if estado:
        qs = qs.filter(estado=estado)
    return render(request, "gestion/reservas_lista.html", {
        "page_obj": paginar(request, qs),
        "estados": Reserva.ESTADOS,
        "estado_actual": estado,
    })


@login_required
def reserva_crear(request):
    reserva = Reserva(usuario=request.user)
    form = ReservaForm(datos_formulario(request), instance=reserva)
    if request.method == "POST" and form.is_valid():
        reserva = form.save()
        registrar(request.user, Historial.CREACION, f"Reserva creada: {reserva}")
        enviar_confirmacion(reserva)
        messages.success(request, "Reserva creada correctamente.")
        return redirect("reservas_lista")
    return render(request, "gestion/formulario.html", {
        "form": form, "titulo": "Nueva reserva", "cancelar_url": "reservas_lista",
    })


@login_required
@require_POST
def reserva_cancelar(request, pk):
    reserva = get_object_or_404(reservas_visibles(request.user), pk=pk)
    if reserva.estado != Reserva.CANCELADA:
        reserva.estado = Reserva.CANCELADA
        reserva.save()
        registrar(request.user, Historial.CAMBIO_ESTADO, f"Reserva #{reserva.pk} cancelada")
        messages.success(request, "Reserva cancelada.")
    return redirect("reservas_lista")


@requiere(*GESTORES)
@require_POST
def reserva_estado(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)
    nuevo = request.POST.get("estado", "")
    if nuevo in dict(Reserva.ESTADOS) and nuevo != reserva.estado:
        anterior = reserva.get_estado_display()
        reserva.estado = nuevo
        try:
            reserva.full_clean()
        except ValidationError as error:
            messages.error(request, " ".join(error.messages))
        else:
            reserva.save()
            registrar(request.user, Historial.CAMBIO_ESTADO,
                      f"Reserva #{reserva.pk}: {anterior} → {reserva.get_estado_display()}")
            messages.success(request, "Estado actualizado.")
    return redirect("reservas_lista")


# ---------- Historial ----------

@requiere(*GESTORES)
def historial_lista(request):
    qs = Historial.objects.select_related("usuario")
    return render(request, "gestion/historial_lista.html", {"page_obj": paginar(request, qs)})


@requiere(*SOLO_ADMIN)
def reserva_eliminar(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)
    if request.method == "POST":
        descripcion = str(reserva)
        reserva.delete()
        registrar(request.user, Historial.ELIMINACION, f"Reserva eliminada: {descripcion}")
        messages.success(request, "Reserva eliminada.")
        return redirect("reservas_lista")
    return render(request, "gestion/confirmar_eliminar.html", {
        "objeto": reserva, "cancelar_url": "reservas_lista", "accion_url": request.path,
    })


# ---------- Perfil de usuario ----------

@login_required
def perfil(request):
    perfil_obj, _ = Perfil.objects.get_or_create(usuario=request.user)
    datos = request.POST if request.method == "POST" else None
    form_usuario = PerfilUsuarioForm(datos, instance=request.user, prefix="usuario")
    form_perfil = PerfilTelefonoForm(datos, instance=perfil_obj, prefix="perfil")
    if request.method == "POST" and form_usuario.is_valid() and form_perfil.is_valid():
        form_usuario.save()
        form_perfil.save()
        registrar(request.user, Historial.MODIFICACION, "Datos de perfil actualizados")
        messages.success(request, "Perfil actualizado.")
        return redirect("perfil")
    return render(request, "gestion/perfil.html", {
        "form_usuario": form_usuario, "form_perfil": form_perfil, "perfil": perfil_obj,
    })


# ---------- Reportes ----------

def reservas_reporte(datos):
    qs = Reserva.objects.select_related("viaje__destino", "usuario").order_by("viaje__fecha_salida", "id")
    if datos.get("desde"):
        qs = qs.filter(viaje__fecha_salida__gte=datos["desde"])
    if datos.get("hasta"):
        qs = qs.filter(viaje__fecha_salida__lte=datos["hasta"])
    if datos.get("destino"):
        qs = qs.filter(viaje__destino=datos["destino"])
    if datos.get("estado"):
        qs = qs.filter(estado=datos["estado"])
    return qs


def reserva_del_reporte(request):
    form = ReporteForm(request.GET)
    reservas = reservas_reporte(form.cleaned_data) if form.is_valid() else Reserva.objects.none()
    return form, reservas


@requiere(*GESTORES)
def reporte(request):
    form, reservas = reserva_del_reporte(request)
    filas = list(reservas)
    return render(request, "gestion/reporte.html", {
        "form": form,
        "reservas": filas,
        "total_reservas": len(filas),
        "total_pasajeros": sum(r.cantidad_pasajeros for r in filas),
        "total_monto": sum(r.viaje.precio * r.cantidad_pasajeros for r in filas
                           if r.estado != Reserva.CANCELADA),
    })


@requiere(*GESTORES)
def reporte_csv(request):
    _, reservas = reserva_del_reporte(request)
    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = 'attachment; filename="reporte_reservas.csv"'
    respuesta.write("\ufeff")  # BOM para que Excel reconozca los acentos
    writer = csv.writer(respuesta, delimiter=";")
    writer.writerow(["ID", "Usuario", "Destino", "Viaje", "Fecha salida", "Pasajeros",
                     "Estado", "Precio unitario", "Monto (sin canceladas)"])
    for r in reservas:
        monto = "" if r.estado == Reserva.CANCELADA else r.viaje.precio * r.cantidad_pasajeros
        writer.writerow([r.pk, r.usuario.get_username(), r.viaje.destino.nombre, r.viaje.titulo,
                         r.viaje.fecha_salida.isoformat(), r.cantidad_pasajeros,
                         r.get_estado_display(), r.viaje.precio, monto])
    return respuesta
