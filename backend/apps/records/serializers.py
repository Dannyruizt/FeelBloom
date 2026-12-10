from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import NOTE_MAX_LENGTH, EmotionRecord

# Margen para relojes de teléfono un poco adelantados.
FUTURE_TOLERANCE = timedelta(minutes=5)


class EmotionRecordSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(required=False)
    recorded_at = serializers.DateTimeField(required=False)
    note = serializers.CharField(
        max_length=NOTE_MAX_LENGTH, required=False, allow_blank=True, trim_whitespace=True
    )

    class Meta:
        model = EmotionRecord
        fields = ("id", "emotion_id", "recorded_at", "note", "created_at", "updated_at")
        read_only_fields = ("created_at", "updated_at")
        extra_kwargs = {
            "emotion_id": {"error_messages": {
                "required": "Selecciona una emoción para continuar.",  # RN-02
                "invalid_choice": "La emoción no existe en el catálogo.",
            }},
        }

    def validate_recorded_at(self, value):
        if value > timezone.now() + FUTURE_TOLERANCE:
            raise serializers.ValidationError("La fecha del registro no puede estar en el futuro.")
        return value

    def create(self, validated_data):
        validated_data.setdefault("recorded_at", timezone.now())
        return super().create(validated_data)


class EmotionRecordUpdateSerializer(serializers.ModelSerializer):
    """Editar solo cambia emoción y nota; id y fecha se conservan (RF-06, RN-05)."""

    note = serializers.CharField(
        max_length=NOTE_MAX_LENGTH, required=False, allow_blank=True, trim_whitespace=True
    )

    class Meta:
        model = EmotionRecord
        fields = ("emotion_id", "note")
        extra_kwargs = {
            "emotion_id": {"error_messages": {"invalid_choice": "La emoción no existe en el catálogo."}},
        }


class RangeQuerySerializer(serializers.Serializer):
    """
    Periodo como instantes. La app calcula "últimos 7 días" o "mes" con la zona horaria
    del teléfono y envía los límites, así "hoy" siempre es el día local del usuario.
    """

    start = serializers.DateTimeField(required=False, help_text="Incluido. ISO 8601.")
    end = serializers.DateTimeField(required=False, help_text="Excluido. ISO 8601.")

    def validate(self, attrs):
        start, end = attrs.get("start"), attrs.get("end")
        if start and end and start >= end:
            raise serializers.ValidationError({"end": ["Debe ser posterior a start."]})
        return attrs


class EmotionStatSerializer(serializers.Serializer):
    emotion_id = serializers.CharField()
    count = serializers.IntegerField()
    percentage = serializers.FloatField()


class StatsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    emotions = EmotionStatSerializer(many=True)
    predominant = serializers.ListField(child=serializers.CharField())
