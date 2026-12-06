from urllib.parse import parse_qs, urlparse

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse


class DashboardAuthorizationTests(TestCase):
    protected_routes = (
        ("dashboard", {}),
        ("logout", {}),
        ("car_list", {}),
        ("car_add", {}),
        ("car_categories", {}),
        ("category_add", {}),
        ("category_delete", {"pk": 1}),
        ("car_brands", {}),
        ("car_edit", {"pk": 1}),
        ("car_delete", {"pk": 1}),
        ("booking_list", {}),
        ("booking_pending", {}),
        ("booking_confirmed", {}),
        ("booking_done", {}),
        ("booking_cancelled", {}),
        ("booking_confirm", {}),
        ("booking_delete", {}),
        ("customer_list", {}),
        ("customer_new", {}),
        ("customer_delete", {}),
        ("stats_revenue", {}),
        ("stats_rentals", {}),
    )

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username="client@example.com",
            email="client@example.com",
            password="AutoLocPass123!",
        )
        self.admin = User.objects.create_superuser(
            username="admin@example.com",
            email="admin@example.com",
            password="AutoLocPass123!",
        )

    def test_anonymous_users_are_redirected_from_every_dashboard_route(self):
        for route_name, kwargs in self.protected_routes:
            with self.subTest(route=route_name):
                route_url = reverse(route_name, kwargs=kwargs)
                response = self.client.get(route_url)
                self.assertEqual(response.status_code, 302)
                self.assertEqual(urlparse(response["Location"]).path, reverse("admin_login"))
                self.assertEqual(
                    parse_qs(urlparse(response["Location"]).query).get("next"),
                    [route_url],
                )

    def test_standard_users_are_forbidden_from_every_dashboard_route(self):
        self.client.force_login(self.user)

        for route_name, kwargs in self.protected_routes:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name, kwargs=kwargs))
                self.assertEqual(response.status_code, 403)

    def test_dashboard_link_is_hidden_from_standard_users(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("accueil"))

        self.assertNotContains(response, reverse("dashboard"))
        self.assertContains(response, reverse("profil"))

    def test_staff_admin_can_access_dashboard_and_statistics(self):
        self.client.force_login(self.admin)

        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("stats_revenue")).status_code, 200)

    def test_staff_user_without_superuser_status_cannot_access_dashboard(self):
        staff_user = User.objects.create_user(
            username="staff@example.com",
            email="staff@example.com",
            password="AutoLocPass123!",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        self.assertFalse(staff_user.is_superuser)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)
        self.assertNotEqual(
            self.client.get(reverse("autoloc_admin:index")).status_code,
            200,
        )

    def test_dashboard_link_is_shown_to_staff_admin(self):
        self.client.force_login(self.admin)

        self.assertContains(self.client.get(reverse("accueil")), reverse("dashboard"))

    def test_inactive_staff_user_is_forbidden(self):
        self.admin.is_active = False
        self.admin.save(update_fields=["is_active"])
        self.client.force_login(self.admin)

        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response["Location"]).path, reverse("admin_login"))
        self.assertNotEqual(
            self.client.get(reverse("autoloc_admin:index")).status_code,
            200,
        )

    def test_superuser_without_staff_flag_is_denied(self):
        self.admin.is_staff = False
        self.admin.save(update_fields=["is_staff"])
        self.client.force_login(self.admin)

        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)
        self.assertNotEqual(self.client.get(reverse("autoloc_admin:index")).status_code, 200)

    def test_only_active_staff_superusers_can_use_django_admin(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("autoloc_admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("autoloc_admin:login"), response["Location"])

        self.client.force_login(self.admin)
        self.assertEqual(
            self.client.get(reverse("autoloc_admin:index")).status_code,
            200,
        )

    def test_mutating_dashboard_endpoints_reject_get(self):
        self.client.force_login(self.admin)
        get_only_post_routes = (
            ("logout", {}),
            ("car_delete", {"pk": 1}),
            ("category_delete", {"pk": 1}),
            ("booking_confirm", {}),
            ("booking_delete", {}),
            ("customer_delete", {}),
        )

        for route_name, kwargs in get_only_post_routes:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name, kwargs=kwargs))
                self.assertEqual(response.status_code, 405)

    def test_csrf_is_required_for_dashboard_mutations(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.admin)

        response = csrf_client.post(
            reverse("booking_confirm"),
            {"confirm_booking": "1"},
        )

        self.assertEqual(response.status_code, 403)
