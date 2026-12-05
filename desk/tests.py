from django.core.management import call_command
from rest_framework.test import APITestCase
from .models import Booking, Slot


class WorkflowTests(APITestCase):
    def setUp(self):
        call_command("seed")

    def test_dashboard(self):
        self.assertContains(self.client.get("/"), "Slotbook")
        self.assertTrue(self.client.get("/api/schedule/").data["slots"])

    def test_seed_is_repeatable(self):
        before = Slot.objects.count()
        call_command("seed")
        self.assertEqual(Slot.objects.count(), before)

    def test_reservation_conflict_and_rebooking(self):
        slot = Slot.objects.first()
        url = f"/api/slots/{slot.pk}/bookings/"
        payload = {"guest": "Demo Guest"}
        first = self.client.post(url, payload, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(self.client.post(url, payload, format="json").status_code, 409)
        self.assertEqual(self.client.delete(f"/api/bookings/{first.data['booking']}/").status_code, 204)
        self.assertEqual(self.client.post(url, payload, format="json").status_code, 201)
        self.assertEqual(Booking.objects.filter(slot=slot).count(), 2)
