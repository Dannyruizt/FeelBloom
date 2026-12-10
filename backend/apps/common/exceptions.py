"""Formato único de errores para que la app los convierta en un resultado que la UI sabe mostrar."""

from rest_framework.views import exception_handler

_CODES = {
    400: "validation_error",
    401: "not_authenticated",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    429: "throttled",
}


def api_exception_handler(exc, context):
    """
    Envuelve los errores de DRF en:
        {"error": {"code": "...", "message": "...", "fields": {...}}}
    `fields` solo aparece en errores de validación (400), con la lista de mensajes por campo.
    """
    response = exception_handler(exc, context)
    if response is None:
        return None  # error no controlado: Django responde 500

    data = response.data
    status_code = response.status_code
    error = {"code": _CODES.get(status_code, "error")}

    if isinstance(data, dict) and "detail" in data and len(data) == 1:
        error["message"] = str(data["detail"])
    elif isinstance(data, dict):
        error["message"] = "Revisa los datos enviados."
        error["fields"] = {
            field: [str(m) for m in (msgs if isinstance(msgs, list) else [msgs])]
            for field, msgs in data.items()
        }
    else:
        error["message"] = " ".join(str(m) for m in data) if isinstance(data, list) else str(data)

    response.data = {"error": error}
    return response
