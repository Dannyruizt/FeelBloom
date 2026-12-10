from django.test import TestCase
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from .models import Role, User


class UserModelTests(TestCase):
    def test_create_user_uses_email_and_hashes_password(self):
        user = User.objects.create_user(
            email="Ana@Correo.com", password="segura123", name="Ana", role=Role.PATIENT
        )
        self.assertEqual(user.email, "Ana@correo.com")  # el dominio se normaliza
        self.assertTrue(user.check_password("segura123"))
        self.assertTrue(user.is_patient)
        self.assertFalse(user.is_staff)

    def test_create_superuser_is_staff(self):
        admin = User.objects.create_superuser(email="admin@feelbloom.app", password="segura123")
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)


class InfrastructureTests(TestCase):
    def test_health(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_schema_is_generated(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)

    def test_errors_use_common_format(self):
        # Sin token, cualquier vista protegida responde 401 con el formato común.
        response = Protected.as_view()(APIRequestFactory().get("/protegido/"))
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data["error"]["code"], "not_authenticated")


class Protected(APIView):
    def get(self, request):
        return Response({})
