from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountAccessTests(TestCase):
    password = "AutoLocPass123!"

    def setUp(self):
        self.user = User.objects.create_user(
            username="client@example.com",
            email="client@example.com",
            password=self.password,
        )

    def test_public_pages_and_personal_profile_remain_available(self):
        self.client.force_login(self.user)

        for route_name in (
            "accueil",
            "catalogue",
            "vehicules_json",
            "contact",
            "profil",
        ):
            with self.subTest(route=route_name):
                self.assertEqual(self.client.get(reverse(route_name)).status_code, 200)

    def test_public_registration_creates_customer_without_admin_permissions(self):
        registration_page = self.client.get(reverse("inscription"))
        self.assertEqual(registration_page.status_code, 200)
        self.assertTemplateUsed(registration_page, "accounts/inscription.html")
        self.assertContains(registration_page, "Créer mon compte client")

        response = self.client.post(
            reverse("inscription"),
            {
                "nom": "Client",
                "prenom": "AutoLoc",
                "email": "new-client@example.com",
                "mdp": self.password,
            },
        )

        self.assertRedirects(response, reverse("connexion"), fetch_redirect_response=False)
        user = User.objects.get(email="new-client@example.com")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(hasattr(user, "customer_profile"))
        self.assertFalse(self.client.session.get("_auth_user_id"))

        login_response = self.client.post(
            reverse("connexion"),
            {"email": user.email, "mdp": self.password},
        )
        self.assertRedirects(login_response, reverse("accueil"), fetch_redirect_response=False)
        self.assertTrue(login_response.wsgi_request.user.is_authenticated)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)

    def test_client_navigation_and_login_offer_client_registration(self):
        response = self.client.get(reverse("accueil"))

        self.assertContains(response, "Créer un compte")
        self.assertContains(response, reverse("inscription"))
        self.assertContains(response, reverse("connexion"))
        self.assertContains(response, "Navigation principale")
        self.assertContains(response, "La flotte")

        login_response = self.client.get(reverse("connexion"))
        self.assertContains(login_response, "Créer un compte client")
        self.assertContains(login_response, reverse("inscription"))
        self.assertContains(login_response, "Navigation principale")

    def test_admin_login_does_not_offer_registration(self):
        response = self.client.get(reverse("admin_login"))
        self.assertNotContains(response, "Créer un compte")
        self.assertNotContains(response, reverse("inscription"))

    def test_admin_login_has_private_layout_and_admin_notice(self):
        response = self.client.get(reverse("admin_login"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/admin_connexion.html")
        self.assertContains(response, "ESPACE ADMINISTRATEUR")
        self.assertContains(
            response,
            "Espace privé dédié à la gestion d'AutoLoc. Accès réservé à l'administrateur autorisé.",
        )
        self.assertNotContains(response, "Navigation principale")
        self.assertNotContains(response, "La flotte")
        self.assertNotContains(response, "Créer un compte")

    def test_admin_login_authenticates_staff_and_rejects_standard_users(self):
        admin = User.objects.create_superuser(
            username="admin@example.com",
            email="admin@example.com",
            password=self.password,
        )
        response = self.client.post(
            reverse("admin_login"),
            {"email": admin.email, "mdp": self.password},
        )

        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        self.assertTrue(response.wsgi_request.user.is_staff)

        self.client.logout()
        response = self.client.post(
            reverse("admin_login"),
            {"email": self.user.email, "mdp": self.password},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, "Identifiants administrateur incorrects.")

    def test_standard_login_returns_to_home_and_never_dashboard(self):
        response = self.client.post(
            reverse("connexion"),
            {
                "email": self.user.email,
                "mdp": self.password,
                "next": reverse("dashboard"),
            },
        )

        self.assertRedirects(response, reverse("accueil"), fetch_redirect_response=False)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertFalse(response.wsgi_request.user.is_staff)

    def test_standard_login_can_continue_to_personal_profile(self):
        response = self.client.post(
            reverse("connexion"),
            {
                "email": self.user.email,
                "mdp": self.password,
                "next": reverse("profil"),
            },
        )

        self.assertRedirects(response, reverse("profil"), fetch_redirect_response=False)

    def test_admin_can_continue_to_dashboard_after_login(self):
        admin = User.objects.create_superuser(
            username="admin@example.com",
            email="admin@example.com",
            password=self.password,
        )

        response = self.client.post(
            reverse("connexion"),
            {
                "email": admin.email,
                "mdp": self.password,
                "next": reverse("dashboard"),
            },
        )

        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)

    def test_logout_ends_session_and_protected_urls_are_inaccessible(self):
        self.client.force_login(self.user)

        logout_response = self.client.get(reverse("deconnexion"))

        self.assertRedirects(logout_response, reverse("accueil"), fetch_redirect_response=False)
        dashboard_response = self.client.get(reverse("dashboard"))
        self.assertRedirects(
            dashboard_response,
            f"{reverse('admin_login')}?next={reverse('dashboard')}",
            fetch_redirect_response=False,
        )

    def test_login_rejects_external_next_url(self):
        response = self.client.post(
            reverse("connexion"),
            {
                "email": self.user.email,
                "mdp": self.password,
                "next": "https://example.com/",
            },
        )

        self.assertRedirects(response, reverse("accueil"), fetch_redirect_response=False)
