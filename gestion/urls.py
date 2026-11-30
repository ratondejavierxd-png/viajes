from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.urls import path, reverse_lazy

from . import api, views
from .forms import LoginForm

urlpatterns = [
    path("login/", LoginView.as_view(template_name="gestion/login.html", authentication_form=LoginForm), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("registro/", views.registro, name="registro"),
    path("", views.dashboard, name="dashboard"),

    path("destinos/", views.destinos_lista, name="destinos_lista"),
    path("destinos/nuevo/", views.destino_crear, name="destino_crear"),
    path("destinos/<int:pk>/editar/", views.destino_editar, name="destino_editar"),
    path("destinos/<int:pk>/eliminar/", views.destino_eliminar, name="destino_eliminar"),

    path("viajes/", views.viajes_lista, name="viajes_lista"),
    path("viajes/nuevo/", views.viaje_crear, name="viaje_crear"),
    path("viajes/<int:pk>/editar/", views.viaje_editar, name="viaje_editar"),
    path("viajes/<int:pk>/eliminar/", views.viaje_eliminar, name="viaje_eliminar"),

    path("reservas/", views.reservas_lista, name="reservas_lista"),
    path("reservas/nueva/", views.reserva_crear, name="reserva_crear"),
    path("reservas/<int:pk>/cancelar/", views.reserva_cancelar, name="reserva_cancelar"),
    path("reservas/<int:pk>/estado/", views.reserva_estado, name="reserva_estado"),

    path("reservas/<int:pk>/eliminar/", views.reserva_eliminar, name="reserva_eliminar"),

    path("perfil/", views.perfil, name="perfil"),
    path("perfil/password/", PasswordChangeView.as_view(
        template_name="gestion/cambiar_password.html",
        success_url=reverse_lazy("perfil"),
    ), name="cambiar_password"),

    path("reportes/", views.reporte, name="reporte"),
    path("reportes/exportar/", views.reporte_csv, name="reporte_csv"),

    path("historial/", views.historial_lista, name="historial_lista"),

    path("api/reservas/", api.ReservaListaAPI.as_view(), name="api_reservas"),
]
