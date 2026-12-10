# FeelBloom API

API REST de FeelBloom 2.0 con Django REST Framework, JWT y documentación OpenAPI.

## Ejecutar en local (Windows, PowerShell)

Requiere Python 3.10 o superior.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env          # luego edita SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

- Salud: http://127.0.0.1:8000/api/health/
- Swagger: http://127.0.0.1:8000/api/docs/
- Panel de administración: http://127.0.0.1:8000/admin/
- Desde el emulador de Android la API se ve en `http://10.0.2.2:8000/`.

Pruebas: `python manage.py test`

## Estructura

```
backend/
├── config/            settings, urls, wsgi
└── apps/
    ├── common/        formato de errores y permisos por rol (IsPatient, IsProfessional)
    ├── accounts/      usuario con rol, register/login, users/me
    ├── records/       P1 · registro emocional
    ├── links/         P2 · invitaciones y vínculos
    ├── activities/    P3 · actividades de bienestar
    ├── contact/       Contáctame
    └── notifications/ dispositivos (devices) y envío de push con Firebase
```

## Endpoints disponibles

| Método y ruta | Sesión | Para qué |
| --- | --- | --- |
| `POST /api/auth/register/` | No | Crear cuenta (`name`, `email`, `password`, `role`, `professional_license` si es profesional) |
| `POST /api/auth/login/` | No | Iniciar sesión; devuelve `access`, `refresh` y `user` |
| `POST /api/auth/refresh/` | No | Nuevo `access` a partir del `refresh` |
| `GET /api/users/me/` | Sí | Datos del usuario dueño del token |
| `POST /api/devices/` | Sí | Registrar el token FCM del teléfono al iniciar sesión |
| `DELETE /api/devices/{token}/` | Sí | Desasociar el teléfono al cerrar sesión |
| `GET /api/records/?start=&end=` | Paciente | Mis registros, del más reciente al más antiguo; `start`/`end` opcionales (ISO 8601) |
| `POST /api/records/` | Paciente | Registrar emoción (`emotion_id`; opcionales `id` UUID, `recorded_at`, `note`) |
| `GET` · `PUT` · `PATCH` · `DELETE /api/records/{id}/` | Paciente | Consultar, editar (solo `emotion_id` y `note`) o eliminar un registro |
| `GET /api/records/stats/?start=&end=` | Paciente | Cantidad y porcentaje por emoción en el periodo |

Con sesión = encabezado `Authorization: Bearer <access>`.

## Formato de errores

Todos los errores responden con la misma forma, para que la app los muestre sin casos especiales:

```json
{"error": {"code": "validation_error", "message": "Revisa los datos enviados.",
           "fields": {"email": ["Ya existe un usuario con este correo."]}}}
```

`code` puede ser `validation_error` (400), `not_authenticated` (401), `forbidden` (403),
`not_found` (404) o `conflict` (409).
