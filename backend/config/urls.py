from django.contrib import admin
from django.http import JsonResponse
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health(_request):
    """Para comprobar desde el navegador o el despliegue que la API responde."""
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    # Documentación OpenAPI (rúbrica, ítem 4)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # Las rutas de cada app se agregan aquí conforme se construyen:
    # path("api/auth/", include("apps.accounts.urls")),
    # path("api/records/", include("apps.records.urls")),
    # ...
]
