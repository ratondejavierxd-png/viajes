# Viajes, reservas y destinos (Django)

Proyecto de la Evaluación Sumativa N°4 – Programación Back-End (TI3041).

**Sitio publicado:** https://ratondejavierxd1.pythonanywhere.com/

## Instalación
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos     # usuarios de prueba y datos de ejemplo
python manage.py runserver
```
Abrir http://127.0.0.1:8000/

## Usuarios de prueba
| Rol | Usuario | Contraseña |
|---|---|---|
| Administrador | admin_prueba | Prueba12345 |
| Agente de viajes | agente_prueba | Prueba12345 |
| Cliente | cliente_prueba | Prueba12345 |

Además, cualquier persona puede crear una cuenta desde **Regístrate** (queda con rol Cliente).

Las contraseñas de estos usuarios son solo para uso de presentación y se cambiarán o eliminarán al término de la evaluación.

## Funcionalidades
- Autenticación: inicio y cierre de sesión, registro, protección de páginas privadas.
- Roles: Administrador (todo), Agente (gestiona destinos, viajes y reservas), Cliente (sus reservas).
  Las restricciones se aplican también al acceder por URL directa.
- CRUD de destinos, viajes y reservas.
- Reglas de negocio en reservas: no reservar viajes ya partidos, no superar los cupos, y no tener dos reservas activas para el mismo viaje.
- Estados de reserva: pendiente, confirmada y cancelada, cambiables desde la interfaz.
- Búsqueda de destinos por nombre o país; filtros de viajes por destino y fecha; paginación en los listados.
- Panel principal con indicadores, gráfico y reservas recientes.
- Perfil: ver y editar datos, cambiar contraseña y ver el rol.
- Reportes con filtros, vista previa y exportación a CSV.
- Historial de operaciones (usuario, operación, fecha y hora).
- API REST (Django REST Framework) en `/api/reservas/`: GET lista reservas y POST crea una. Usa la misma base de datos que la web.
- Correo de confirmación al crear una reserva (en desarrollo se imprime en la terminal).

## Variables de entorno (producción)
- `DJANGO_SECRET_KEY`: clave secreta.
- `DJANGO_DEBUG`: `0` en producción.
- `DJANGO_ALLOWED_HOSTS`: dominios separados por coma.
- `DJANGO_EMAIL_BACKEND`: backend de correo (por ejemplo SMTP).

## Endpoints de la API
| Método | URL | Descripción |
|---|---|---|
| GET | `/api/reservas/` | Lista reservas (las propias, o todas si es agente/administrador). |
| POST | `/api/reservas/` | Crea una reserva. Body JSON: `{"viaje": 1, "cantidad_pasajeros": 2}`. |

La autenticación es con sesión o Basic Auth (útil en Postman).

## Declaración sobre uso de herramientas de inteligencia artificial
Para el desarrollo de este proyecto utilicé Claude (Anthropic) como apoyo. Lo usé para:
- Definir la arquitectura del proyecto: estructura de carpetas, modelos, roles y reglas de negocio.
- Generar un primer borrador del código (configuración de Django, modelos, vistas, formularios, plantillas, API con Django REST Framework y comando de carga de datos), que luego revisé, ajusté y probé.
- Resolver errores durante la instalación, configuración y despliegue en PythonAnywhere.
- Redactar partes de esta documentación.

Las decisiones de diseño, la verificación del funcionamiento y la integración final del sistema fueron revisadas y probadas por mí. No utilicé otras herramientas de inteligencia artificial.
