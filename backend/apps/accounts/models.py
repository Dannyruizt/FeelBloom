from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class Role(models.TextChoices):
    PATIENT = "patient", "Paciente"
    PROFESSIONAL = "professional", "Profesional"


class UserManager(BaseUserManager):
    """El correo es el identificador para iniciar sesión (no hay username)."""

    use_in_migrations = True

    def get_by_natural_key(self, email):
        # El inicio de sesión no distingue mayúsculas en el correo.
        return self.get(email__iexact=email)

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("El correo es obligatorio.")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        # El administrador solo usa el panel de Django; su rol de app no importa (RN-11).
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", Role.PROFESSIONAL)
        extra.setdefault("name", "Administrador")
        return self._create_user(email, password, **extra)


class User(AbstractUser):
    """
    Cuenta de FeelBloom. Cada cuenta tiene exactamente un rol que no cambia (RN-11).
    Se define antes de la primera migración: cambiar el modelo de usuario después es muy costoso.
    """

    username = None
    first_name = None
    last_name = None

    email = models.EmailField("correo", unique=True)
    name = models.CharField("nombre", max_length=120)
    role = models.CharField("rol", max_length=12, choices=Role.choices)
    professional_license = models.CharField(
        "cédula profesional", max_length=20, blank=True,
        help_text="Solo para profesionales.",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    objects = UserManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self):
        return f"{self.name} <{self.email}>"

    @property
    def is_patient(self):
        return self.role == Role.PATIENT

    @property
    def is_professional(self):
        return self.role == Role.PROFESSIONAL
