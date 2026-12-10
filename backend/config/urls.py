from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.accounts.urls import auth_urlpatterns, users_urlpatterns


def health(_request):
    """Para comprobar desde el navegador o el despliegue que la API responde."""
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    # Documentación OpenAPI (rúbrica, ítem 4)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # Autenticación y usuario
    path("api/auth/", include(auth_urlpatterns)),
    path("api/users/", include(users_urlpatterns)),
    path("api/devices/", include("apps.notifications.urls")),
    # P1 · Registro emocional
    path("api/records/", include("apps.records.urls")),
    # Siguientes: invitations/links (P2), activities (P3), contact
]
