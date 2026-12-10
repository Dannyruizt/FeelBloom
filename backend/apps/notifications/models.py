from django.conf import settings
from django.db import models


class Device(models.Model):
    """
    Teléfono que recibe notificaciones push de un usuario.
    Se registra al iniciar sesión y se borra al cerrarla (rúbrica, ítem 7).
    """

    class Platform(models.TextChoices):
        ANDROID = "android", "Android"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="devices"
    )
    # Token de registro de Firebase Cloud Messaging; identifica al teléfono.
    token = models.CharField(max_length=255, unique=True)
    platform = models.CharField(max_length=10, choices=Platform.choices, default=Platform.ANDROID)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "dispositivo"
        verbose_name_plural = "dispositivos"

    def __str__(self):
        return f"{self.user} · {self.platform}"
