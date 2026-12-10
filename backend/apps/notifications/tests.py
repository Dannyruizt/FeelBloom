from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import Role, User

from .models import Device


class DeviceTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user(
            email="ana@correo.com", password="Florecer2026", name="Ana", role=Role.PATIENT
        )
        self.luis = User.objects.create_user(
            email="luis@correo.com", password="Florecer2026", name="Luis",
            role=Role.PROFESSIONAL, professional_license="1",
        )
        self.client = APIClient()

    def as_user(self, user):
        self.client.force_authenticate(user)

    def test_requires_session(self):
        response = self.client.post("/api/devices/", {"token": "abc"}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_register_device(self):
        self.as_user(self.ana)
        response = self.client.post("/api/devices/", {"token": "abc"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Device.objects.get(token="abc").user, self.ana)

    def test_registering_again_is_200_without_duplicates(self):
        self.as_user(self.ana)
        self.client.post("/api/devices/", {"token": "abc"}, format="json")
        response = self.client.post("/api/devices/", {"token": "abc"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Device.objects.count(), 1)

    def test_same_phone_moves_to_new_user(self):
        self.as_user(self.ana)
        self.client.post("/api/devices/", {"token": "abc"}, format="json")
        self.as_user(self.luis)
        self.client.post("/api/devices/", {"token": "abc"}, format="json")
        self.assertEqual(Device.objects.get(token="abc").user, self.luis)

    def test_delete_only_own_device(self):
        Device.objects.create(user=self.ana, token="abc")
        self.as_user(self.luis)
        self.assertEqual(self.client.delete("/api/devices/abc/").status_code, 204)
        self.assertTrue(Device.objects.filter(token="abc").exists())  # no era suyo
        self.as_user(self.ana)
        self.client.delete("/api/devices/abc/")
        self.assertFalse(Device.objects.filter(token="abc").exists())
