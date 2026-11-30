from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Perfil


def rol_de(user):
    perfil = getattr(user, "perfil", None)
    return perfil.rol if perfil else Perfil.CLIENTE


def es_admin(user):
    return user.is_authenticated and (user.is_superuser or rol_de(user) == Perfil.ADMINISTRADOR)


def es_gestor(user):
    return user.is_authenticated and (
        user.is_superuser or rol_de(user) in (Perfil.ADMINISTRADOR, Perfil.AGENTE)
    )


def requiere(*roles):
    """Exige sesión iniciada y que el rol del usuario esté en `roles`."""
    def decorador(vista):
        @login_required
        @wraps(vista)
        def envoltorio(request, *args, **kwargs):
            if request.user.is_superuser or rol_de(request.user) in roles:
                return vista(request, *args, **kwargs)
            raise PermissionDenied
        return envoltorio
    return decorador
