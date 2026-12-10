import uuid

from django.conf import settings
from django.db import models

from .catalog import Emotion

NOTE_MAX_LENGTH = 280


class EmotionRecord(models.Model):
    """
    Registro emocional (RN-01: cada uno es independiente).
    El id lo puede generar la app (UUID) para que reintentar un envío no cree duplicados (RNF-10).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="emotion_records"
    )
    emotion_id = models.CharField("emoción", max_length=20, choices=Emotion.choices)
    # Momento del registro con la hora del dispositivo (RN-04). No cambia al editar (RF-06).
    recorded_at = models.DateTimeField("fecha del registro")
    note = models.CharField("nota", max_length=NOTE_MAX_LENGTH, blank=True)  # opcional (RN-03)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-recorded_at"]  # más reciente primero (RF-05)
        indexes = [models.Index(fields=["patient", "-recorded_at"])]
        verbose_name = "registro emocional"
        verbose_name_plural = "registros emocionales"

    def __str__(self):
        return f"{self.patient} · {self.emotion_id} · {self.recorded_at:%Y-%m-%d %H:%M}"
