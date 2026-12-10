from django.contrib.auth import authenticate, password_validation
from rest_framework import serializers
from apps.common.exceptions import InvalidCredentials
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Role, User


class UserSerializer(serializers.ModelSerializer):
    """Lo que la app sabe del usuario: se devuelve en register, login y users/me."""

    class Meta:
        model = User
        fields = ("id", "name", "email", "role", "professional_license", "date_joined")
        read_only_fields = fields


def tokens_for(user):
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8, style={"input_type": "password"})
    role = serializers.ChoiceField(choices=Role.choices)
    professional_license = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def validate_email(self, value):
        email = User.objects.normalize_email(value).lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Ya existe una cuenta con este correo.")
        return email

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("El nombre es obligatorio.")
        return value

    def validate(self, attrs):
        license_ = attrs.get("professional_license", "").strip()
        if attrs["role"] == Role.PROFESSIONAL and not license_:
            raise serializers.ValidationError(
                {"professional_license": ["La cédula profesional es obligatoria para profesionales."]}
            )
        # La cédula solo tiene sentido para profesionales.
        attrs["professional_license"] = license_ if attrs["role"] == Role.PROFESSIONAL else ""

        candidate = User(email=attrs["email"], name=attrs["name"])
        try:
            password_validation.validate_password(attrs["password"], candidate)
        except Exception as error:  # django.core.exceptions.ValidationError
            raise serializers.ValidationError({"password": list(error.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            email=attrs["email"].lower(),
            password=attrs["password"],
        )
        if user is None:
            # 401 con un mensaje que no revela si el correo existe.
            raise InvalidCredentials()
        attrs["user"] = user
        return attrs


class AuthResponseSerializer(serializers.Serializer):
    """Solo documenta en Swagger la respuesta de register y login."""

    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()
