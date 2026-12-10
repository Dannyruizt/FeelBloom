import uuid
from datetime import timedelta

from django.test import SimpleTestCase, TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import Role, User

from .models import EmotionRecord
from .services import emotion_stats

URL = "/api/records/"


def make_user(email, role=Role.PATIENT):
    extra = {"professional_license": "1"} if role == Role.PROFESSIONAL else {}
    return User.objects.create_user(email=email, password="Florecer2026", name="X", role=role, **extra)


class EmotionStatsTests(SimpleTestCase):
    def test_empty_period_has_no_percentages(self):
        self.assertEqual(emotion_stats([]), {"total": 0, "emotions": [], "predominant": []})

    def test_counts_percentages_and_order(self):
        stats = emotion_stats(["calm", "happiness", "calm", "sadness"])
        self.assertEqual(stats["total"], 4)
        self.assertEqual(stats["emotions"][0], {"emotion_id": "calm", "count": 2, "percentage": 50.0})
        self.assertEqual(sum(e["percentage"] for e in stats["emotions"]), 100.0)
        self.assertEqual(stats["predominant"], ["calm"])

    def test_tie_returns_all_predominant(self):
        stats = emotion_stats(["anger", "love"])
        self.assertEqual(stats["predominant"], ["love", "anger"])  # orden del catálogo

    def test_unknown_emotions_are_ignored(self):
        self.assertEqual(emotion_stats(["calm", "boredom"])["total"], 1)


class RecordApiTests(TestCase):
    def setUp(self):
        self.ana = make_user("ana@correo.com")
        self.bea = make_user("bea@correo.com")
        self.client = APIClient()
        self.client.force_authenticate(self.ana)

    def create(self, **data):
        return self.client.post(URL, {"emotion_id": "calm", **data}, format="json")

    # --- Crear (HU-05) ---

    def test_create_minimal_sets_date_automatically(self):
        response = self.create()
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body["emotion_id"], "calm")
        self.assertEqual(body["note"], "")
        self.assertIsNotNone(body["recorded_at"])
        self.assertEqual(EmotionRecord.objects.get().patient, self.ana)

    def test_emotion_is_required(self):
        response = self.client.post(URL, {"note": "hola"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["fields"]["emotion_id"],
                         ["Selecciona una emoción para continuar."])

    def test_unknown_emotion_is_rejected(self):
        self.assertEqual(self.create(emotion_id="boredom").status_code, 400)

    def test_note_max_280(self):
        self.assertEqual(self.create(note="a" * 281).status_code, 400)
        self.assertEqual(self.create(note="a" * 280).status_code, 201)

    def test_future_date_is_rejected(self):
        future = (timezone.now() + timedelta(hours=2)).isoformat()
        self.assertEqual(self.create(recorded_at=future).status_code, 400)

    def test_retry_with_same_id_does_not_duplicate(self):
        record_id = str(uuid.uuid4())
        self.assertEqual(self.create(id=record_id).status_code, 201)
        retry = self.create(id=record_id)
        self.assertEqual(retry.status_code, 200)
        self.assertEqual(EmotionRecord.objects.count(), 1)

    def test_same_id_from_another_patient_is_409(self):
        record_id = str(uuid.uuid4())
        self.create(id=record_id)
        self.client.force_authenticate(self.bea)
        self.assertEqual(self.create(id=record_id).status_code, 409)

    def test_several_records_same_day(self):
        self.create()
        self.create(emotion_id="love")
        self.assertEqual(EmotionRecord.objects.count(), 2)

    # --- Consultar (HU-07) ---

    def test_list_only_mine_most_recent_first(self):
        now = timezone.now()
        old = EmotionRecord.objects.create(patient=self.ana, emotion_id="calm", recorded_at=now - timedelta(days=2))
        new = EmotionRecord.objects.create(patient=self.ana, emotion_id="love", recorded_at=now)
        EmotionRecord.objects.create(patient=self.bea, emotion_id="anger", recorded_at=now)
        ids = [r["id"] for r in self.client.get(URL).json()]
        self.assertEqual(ids, [str(new.id), str(old.id)])

    def test_list_filters_by_range(self):
        now = timezone.now()
        EmotionRecord.objects.create(patient=self.ana, emotion_id="calm", recorded_at=now - timedelta(days=10))
        recent = EmotionRecord.objects.create(patient=self.ana, emotion_id="love", recorded_at=now - timedelta(days=1))
        start = (now - timedelta(days=7)).isoformat()
        response = self.client.get(URL, {"start": start})
        self.assertEqual([r["id"] for r in response.json()], [str(recent.id)])

    def test_invalid_range_is_400(self):
        now = timezone.now()
        response = self.client.get(URL, {"start": now.isoformat(), "end": (now - timedelta(days=1)).isoformat()})
        self.assertEqual(response.status_code, 400)

    def test_empty_list(self):
        self.assertEqual(self.client.get(URL).json(), [])

    # --- Editar y eliminar (HU-06) ---

    def test_edit_keeps_id_and_date(self):
        record = EmotionRecord.objects.create(
            patient=self.ana, emotion_id="calm", recorded_at=timezone.now() - timedelta(days=3), note="a"
        )
        response = self.client.patch(f"{URL}{record.id}/", {
            "emotion_id": "love", "note": "b", "recorded_at": timezone.now().isoformat(),
        }, format="json")
        self.assertEqual(response.status_code, 200)
        record.refresh_from_db()
        self.assertEqual((record.emotion_id, record.note), ("love", "b"))
        self.assertEqual(response.json()["id"], str(record.id))
        self.assertLess(record.recorded_at, timezone.now() - timedelta(days=2))  # fecha intacta

    def test_put_requires_emotion(self):
        record = EmotionRecord.objects.create(patient=self.ana, emotion_id="calm", recorded_at=timezone.now())
        self.assertEqual(self.client.put(f"{URL}{record.id}/", {"note": "x"}, format="json").status_code, 400)

    def test_delete(self):
        record = EmotionRecord.objects.create(patient=self.ana, emotion_id="calm", recorded_at=timezone.now())
        self.assertEqual(self.client.delete(f"{URL}{record.id}/").status_code, 204)
        self.assertFalse(EmotionRecord.objects.exists())

    def test_cannot_touch_another_patients_record(self):
        record = EmotionRecord.objects.create(patient=self.bea, emotion_id="calm", recorded_at=timezone.now())
        self.assertEqual(self.client.get(f"{URL}{record.id}/").status_code, 404)
        self.assertEqual(self.client.delete(f"{URL}{record.id}/").status_code, 404)
        self.assertTrue(EmotionRecord.objects.filter(pk=record.pk).exists())

    def test_non_uuid_path_is_404(self):
        self.assertEqual(self.client.get(f"{URL}no-es-uuid/").status_code, 404)

    # --- Estadísticas (HU-08) ---

    def test_stats(self):
        now = timezone.now()
        for emotion in ["calm", "calm", "love"]:
            EmotionRecord.objects.create(patient=self.ana, emotion_id=emotion, recorded_at=now)
        EmotionRecord.objects.create(patient=self.bea, emotion_id="anger", recorded_at=now)
        body = self.client.get(f"{URL}stats/").json()
        self.assertEqual(body["total"], 3)
        self.assertEqual(body["predominant"], ["calm"])
        self.assertEqual(body["emotions"][0]["percentage"], 66.7)

    # --- Permisos ---

    def test_requires_session(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(URL).status_code, 401)

    def test_professional_gets_403(self):
        self.client.force_authenticate(make_user("luis@correo.com", Role.PROFESSIONAL))
        self.assertEqual(self.client.get(URL).status_code, 403)
        self.assertEqual(self.create().status_code, 403)
