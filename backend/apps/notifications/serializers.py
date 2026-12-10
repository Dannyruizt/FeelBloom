from rest_framework import serializers

from .models import Device


class DeviceSerializer(serializers.ModelSerializer):
    # El token es único en la tabla; la vista hace "upsert", así que no se valida aquí.
    token = serializers.CharField(max_length=255)

    class Meta:
        model = Device
        fields = ("token", "platform", "updated_at")
        read_only_fields = ("updated_at",)
