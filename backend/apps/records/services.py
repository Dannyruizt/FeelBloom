"""
Lógica de P1 que no depende de HTTP. La usan las vistas del paciente y, en P2,
la vista de frecuencias del profesional.
"""

from collections import Counter

from .catalog import Emotion
from .models import EmotionRecord


def records_in_range(patient, start=None, end=None):
    """Registros del paciente en [start, end). Sin límites = todo el historial."""
    qs = EmotionRecord.objects.filter(patient=patient)
    if start is not None:
        qs = qs.filter(recorded_at__gte=start)
    if end is not None:
        qs = qs.filter(recorded_at__lt=end)
    return qs


def emotion_stats(emotion_ids):
    """
    Cantidad y porcentaje por emoción (RN-06): cantidad × 100 / total del periodo.
    Recibe los emotion_id de los registros del periodo.
    Sin registros devuelve total 0 y lista vacía: no se calculan porcentajes.
    Solo cuenta números; no califica ninguna emoción (RN-08).
    """
    valid = set(Emotion.values)
    counts = Counter(e for e in emotion_ids if e in valid)
    total = sum(counts.values())
    if total == 0:
        return {"total": 0, "emotions": [], "predominant": []}

    emotions = [
        {"emotion_id": emotion_id, "count": count, "percentage": round(count * 100 / total, 1)}
        for emotion_id, count in counts.items()
    ]
    # Más frecuente primero; empate → orden del catálogo, para que el resultado sea estable.
    order = {value: i for i, value in enumerate(Emotion.values)}
    emotions.sort(key=lambda e: (-e["count"], order[e["emotion_id"]]))

    top = emotions[0]["count"]
    predominant = [e["emotion_id"] for e in emotions if e["count"] == top]  # empate: todas
    return {"total": total, "emotions": emotions, "predominant": predominant}
