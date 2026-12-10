from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Device
from .serializers import DeviceSerializer


@extend_schema(tags=["devices"])
class DeviceListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=DeviceSerializer, responses={200: DeviceSerializer, 201: DeviceSerializer})
    def post(self, request):
        """
        Registra el token FCM del teléfono para el usuario actual (al iniciar sesión).
        Si el token ya existía —por ejemplo, otra cuenta usó antes este teléfono—
        pasa al usuario actual, para que nadie reciba notificaciones ajenas.
        """
        serializer = DeviceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        device, created = Device.objects.update_or_create(
            token=serializer.validated_data["token"],
            defaults={
                "user": request.user,
                "platform": serializer.validated_data.get("platform", Device.Platform.ANDROID),
            },
        )
        return Response(
            DeviceSerializer(device).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


@extend_schema(tags=["devices"])
class DeviceDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={204: None})
    def delete(self, request, token):
        """Desasocia el teléfono al cerrar sesión. Si no existe, responde 204 igual (idempotente)."""
        Device.objects.filter(user=request.user, token=token).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
