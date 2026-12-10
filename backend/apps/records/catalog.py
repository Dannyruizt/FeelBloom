"""
Ids del catálogo de emociones. El nombre, icono y color viven en la app (EmotionCatalog);
el servidor solo necesita saber qué ids son válidos.
"""

from django.db import models


class Emotion(models.TextChoices):
    HAPPINESS = "happiness", "Felicidad"
    CALM = "calm", "Tranquilidad"
    LOVE = "love", "Amor"
    ENTHUSIASM = "enthusiasm", "Entusiasmo"
    SADNESS = "sadness", "Tristeza"
    ANGER = "anger", "Enojo"
    ANXIETY = "anxiety", "Ansiedad"
    TIREDNESS = "tiredness", "Cansancio"
