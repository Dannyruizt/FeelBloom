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
    ├── accounts/      usuario con rol, register/login, users/me, devices
    ├── records/       P1 · registro emocional
    ├── links/         P2 · invitaciones y vínculos
    ├── activities/    P3 · actividades de bienestar
    ├── contact/       Contáctame
    └── notifications/ envío de push con Firebase Admin SDK
```

## Formato de errores

Todos los errores responden con la misma forma, para que la app los muestre sin casos especiales:

```json
{"error": {"code": "validation_error", "message": "Revisa los datos enviados.",
           "fields": {"email": ["Ya existe un usuario con este correo."]}}}
```

`code` puede ser `validation_error` (400), `not_authenticated` (401), `forbidden` (403),
`not_found` (404) o `conflict` (409).
