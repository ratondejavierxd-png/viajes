from .permisos import es_admin, es_gestor


def roles(request):
    return {"es_gestor": es_gestor(request.user), "es_admin": es_admin(request.user)}
