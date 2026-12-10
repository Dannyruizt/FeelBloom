from django.test import TestCase
from rest_framework.response import Response
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate
from rest_framework.views import APIView

from apps.common.permissions import IsPatient, IsProfessional

from .models import Role, User

PASSWORD = "Florecer2026"


def make_user(email="ana@correo.com", role=Role.PATIENT, **extra):
    return User.objects.create_user(email=email, password=PASSWORD, name="Ana", role=role, **extra)


class UserModelTests(TestCase):
    def test_create_user_uses_email_and_hashes_password(self):
        user = User.objects.create_user(
            email="Ana@Correo.com", password=PASSWORD, name="Ana", role=Role.PATIENT
        )
        self.assertEqual(user.email, "Ana@correo.com")  # el dominio se normaliza
        self.assertTrue(user.check_password(PASSWORD))
        self.assertTrue(user.is_patient)
        self.assertFalse(user.is_staff)

    def test_create_superuser_is_staff(self):
        admin = User.objects.create_superuser(email="admin@feelbloom.app", password=PASSWORD)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)


class RegisterTests(TestCase):
    url = "/api/auth/register/"

    def setUp(self):
        self.client = APIClient()

    def test_patient_registers_and_gets_tokens(self):
        response = self.client.post(self.url, {
            "name": "Ana", "email": "Ana@Correo.com", "password": PASSWORD, "role": "patient",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertIn("access", body)
        self.assertIn("refresh", body)
        self.assertEqual(body["user"]["email"], "ana@correo.com")
        self.assertEqual(body["user"]["role"], "patient")
        self.assertEqual(body["user"]["professional_license"], "")

    def test_professional_requires_license(self):
        response = self.client.post(self.url, {
            "name": "Luis", "email": "luis@correo.com", "password": PASSWORD, "role": "professional",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        error = response.json()["error"]
        self.assertEqual(error["code"], "validation_error")
        self.assertIn("professional_license", error["fields"])

    def test_professional_with_license(self):
        response = self.client.post(self.url, {
            "name": "Luis", "email": "luis@correo.com", "password": PASSWORD,
            "role": "professional", "professional_license": "12345678",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["user"]["professional_license"], "12345678")

    def test_patient_license_is_ignored(self):
        response = self.client.post(self.url, {
            "name": "Ana", "email": "ana@correo.com", "password": PASSWORD,
            "role": "patient", "professional_license": "999",
        }, format="json")
        self.assertEqual(response.json()["user"]["professional_license"], "")

    def test_duplicate_email_is_rejected_ignoring_case(self):
        make_user(email="ana@correo.com")
        response = self.client.post(self.url, {
            "name": "Otra", "email": "ANA@correo.com", "password": PASSWORD, "role": "patient",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.json()["error"]["fields"])

    def test_weak_password_is_rejected(self):
        response = self.client.post(self.url, {
            "name": "Ana", "email": "ana@correo.com", "password": "12345678", "role": "patient",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.json()["error"]["fields"])

    def test_invalid_role_is_rejected(self):
        response = self.client.post(self.url, {
            "name": "Ana", "email": "ana@correo.com", "password": PASSWORD, "role": "admin",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("role", response.json()["error"]["fields"])


class LoginAndMeTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = make_user()

    def login(self, email="ana@correo.com", password=PASSWORD):
        return self.client.post("/api/auth/login/", {"email": email, "password": password}, format="json")

    def test_login_returns_tokens_and_role(self):
        response = self.login(email="ANA@correo.com")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["role"], "patient")

    def test_wrong_password_is_401_with_message(self):
        response = self.login(password="incorrecta")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"]["message"], "Correo o contraseña incorrectos.")

    def test_me_requires_token(self):
        response = self.client.get("/api/users/me/")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"]["code"], "not_authenticated")

    def test_me_with_token(self):
        access = self.login().json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        response = self.client.get("/api/users/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["email"], "ana@correo.com")

    def test_invalid_token_is_401(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer no-es-un-token")
        self.assertEqual(self.client.get("/api/users/me/").status_code, 401)

    def test_refresh_returns_new_access(self):
        refresh = self.login().json()["refresh"]
        response = self.client.post("/api/auth/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.json())


class RolePermissionTests(TestCase):
    """401 sin sesión, 403 con el rol equivocado (rúbrica, ítem 4)."""

    def call(self, permission, user=None):
        view = type("V", (APIView,), {
            "permission_classes": [permission],
            "get": lambda self, request: Response({}),
        }).as_view()
        request = APIRequestFactory().get("/x/")
        if user:
            force_authenticate(request, user=user)
        return view(request)

    def test_without_session_is_401(self):
        response = self.call(IsPatient)
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data["error"]["code"], "not_authenticated")

    def test_wrong_role_is_403(self):
        patient = make_user()
        response = self.call(IsProfessional, patient)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["error"]["code"], "forbidden")

    def test_right_role_passes(self):
        pro = make_user(email="luis@correo.com", role=Role.PROFESSIONAL, professional_license="1")
        self.assertEqual(self.call(IsProfessional, pro).status_code, 200)


class InfrastructureTests(TestCase):
    def test_health(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.json(), {"status": "ok"})

    def test_schema_is_generated(self):
        self.assertEqual(self.client.get("/api/schema/").status_code, 200)
