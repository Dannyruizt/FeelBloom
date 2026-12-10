from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import APIException
from rest_framework.response import Response

from apps.common.permissions import IsPatient

from .models import EmotionRecord
from .serializers import (
    EmotionRecordSerializer,
    EmotionRecordUpdateSerializer,
    RangeQuerySerializer,
    StatsSerializer,
)
from .services import emotion_stats, records_in_range

RANGE_PARAMS = [
    OpenApiParameter("start", str, description="Inicio del periodo (incluido), ISO 8601."),
    OpenApiParameter("end", str, description="Fin del periodo (excluido), ISO 8601."),
]


class IdConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Ya existe un registro con ese id."
    default_code = "conflict"


@extend_schema_view(
    list=extend_schema(summary="Mis registros (más reciente primero)", parameters=RANGE_PARAMS),
    create=extend_schema(summary="Registrar una emoción (HU-05)"),
    retrieve=extend_schema(summary="Un registro"),
    update=extend_schema(summary="Editar emoción y nota (HU-06)",
                         request=EmotionRecordUpdateSerializer, responses=EmotionRecordSerializer),
    partial_update=extend_schema(summary="Editar emoción y/o nota (HU-06)",
                                 request=EmotionRecordUpdateSerializer, responses=EmotionRecordSerializer),
    destroy=extend_schema(summary="Eliminar un registro (HU-06)"),
)
@extend_schema(tags=["records"])
class EmotionRecordViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """P1 · Registro emocional. Solo pacientes, y cada uno ve únicamente lo suyo."""

    permission_classes = [IsPatient]
    serializer_class = EmotionRecordSerializer
    # Solo UUID en la ruta: cualquier otra cosa responde 404 en vez de un error 500.
    lookup_value_regex = "[0-9a-fA-F-]{36}"

    def get_queryset(self):
        # Un registro ajeno responde 404, no 403: no se revela que existe.
        return EmotionRecord.objects.filter(patient=self.request.user)

    def _range(self):
        query = RangeQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return query.validated_data.get("start"), query.validated_data.get("end")

    def list(self, request, *args, **kwargs):
        start, end = self._range()
        records = records_in_range(request.user, start, end)
        return Response(EmotionRecordSerializer(records, many=True).data)

    def create(self, request, *args, **kwargs):
        serializer = EmotionRecordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        record_id = serializer.validated_data.get("id")
        if record_id is not None:
            existing = EmotionRecord.objects.filter(pk=record_id).first()
            if existing is not None:
                if existing.patient_id != request.user.id:
                    raise IdConflict()
                # Reintento del mismo envío: se devuelve el registro sin duplicarlo (RNF-10).
                return Response(EmotionRecordSerializer(existing).data, status=status.HTTP_200_OK)

        record = serializer.save(patient=request.user)
        return Response(EmotionRecordSerializer(record).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        record = self.get_object()
        serializer = EmotionRecordUpdateSerializer(
            record, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(EmotionRecordSerializer(record).data)

    @extend_schema(summary="Mis frecuencias por emoción (HU-08)", parameters=RANGE_PARAMS,
                   responses=StatsSerializer)
    @action(detail=False, methods=["get"])
    def stats(self, request):
        start, end = self._range()
        emotion_ids = records_in_range(request.user, start, end).values_list("emotion_id", flat=True)
        return Response(emotion_stats(emotion_ids))
