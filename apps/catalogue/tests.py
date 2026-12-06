import json
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Reservation, Vehicule


class ReservationSecurityTests(TestCase):
    password = "AutoLocPass123!"

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username="client@example.com",
            email="client@example.com",
            password=self.password,
        )
        self.vehicle = Vehicule.objects.create(
            categorie="citadine",
            marque="Toyota",
            modele="Test",
            tarif_jour=1200,
            motorisation="Essence",
            places=5,
            annee=2024,
            boite="Manuelle",
            consommation=5,
            transmission="Traction",
            caution=10000,
        )
        self.url = reverse("reserver", kwargs={"vehicule_id": self.vehicle.pk})
        self.date_start = timezone.localdate() + timedelta(days=1)
        self.date_end = self.date_start + timedelta(days=2)
        self.client.force_login(self.user)

    def post_dates(self, start=None, end=None):
        return self.client.post(
            self.url,
            {
                "date_debut": (start or self.date_start).isoformat(),
                "date_fin": (end or self.date_end).isoformat(),
            },
        )

    def test_reservation_endpoint_rejects_get(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_reservation_requires_dates_and_valid_order(self):
        missing = self.client.post(self.url, {})
        self.assertEqual(missing.status_code, 400)

        invalid_order = self.post_dates(start=self.date_end, end=self.date_start)
        self.assertEqual(invalid_order.status_code, 400)

    def test_reservation_rejects_dates_in_the_past(self):
        past = timezone.localdate() - timedelta(days=1)

        response = self.post_dates(start=past, end=past + timedelta(days=2))

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_model_validation_rejects_invalid_and_overlapping_dates(self):
        invalid = Reservation(
            utilisateur=self.user,
            vehicule=self.vehicle,
            date_debut=self.date_end,
            date_fin=self.date_start,
        )
        with self.assertRaises(ValidationError):
            invalid.full_clean()

        Reservation.objects.create(
            utilisateur=self.user,
            vehicule=self.vehicle,
            date_debut=self.date_start,
            date_fin=self.date_end,
        )
        overlapping = Reservation(
            utilisateur=self.user,
            vehicule=self.vehicle,
            date_debut=self.date_start + timedelta(days=1),
            date_fin=self.date_end + timedelta(days=1),
        )
        with self.assertRaises(ValidationError):
            overlapping.full_clean()

    def test_reservation_uses_server_price_and_rejects_overlaps(self):
        response = self.post_dates()
        self.assertEqual(response.status_code, 200)
        payload = json.loads(response.content)
        self.assertEqual(payload["montant_total"], 2400)
        self.assertEqual(Reservation.objects.count(), 1)

        overlapping = self.post_dates(
            start=self.date_start + timedelta(days=1),
            end=self.date_end + timedelta(days=1),
        )
        self.assertEqual(overlapping.status_code, 409)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_reservation_endpoint_enforces_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        response = csrf_client.post(
            self.url,
            {
                "date_debut": self.date_start.isoformat(),
                "date_fin": self.date_end.isoformat(),
            },
        )

        self.assertEqual(response.status_code, 403)
