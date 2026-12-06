from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse


class AccountAccessTests(TestCase):
    password = "AutoLocPass123!"

    def setUp(self):
        cache.clear()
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
                "is_staff": "true",
                "is_superuser": "true",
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

        self.assertEqual(self.client.get(reverse("deconnexion")).status_code, 405)
        logout_response = self.client.post(reverse("deconnexion"))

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

    def test_registration_enforces_password_validators_and_ignores_role_fields(self):
        response = self.client.post(
            reverse("inscription"),
            {
                "nom": "Client",
                "prenom": "AutoLoc",
                "email": "weak@example.com",
                "mdp": "123456",
                "is_staff": "true",
                "is_superuser": "true",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="weak@example.com").exists())

    def test_admin_login_rejects_external_next_url(self):
        admin = User.objects.create_superuser(
            username="admin@example.com",
            email="admin@example.com",
            password=self.password,
        )

        response = self.client.post(
            reverse("admin_login"),
            {
                "email": admin.email,
                "mdp": self.password,
                "next": "https://example.com/",
            },
        )

        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)

    def test_inactive_accounts_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("connexion"),
            {"email": self.user.email, "mdp": self.password},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_repeated_login_failures_are_rate_limited(self):
        for _ in range(5):
            response = self.client.post(
                reverse("connexion"),
                {"email": self.user.email, "mdp": "incorrect"},
            )
            self.assertEqual(response.status_code, 200)

        blocked = self.client.post(
            reverse("connexion"),
            {"email": self.user.email, "mdp": "incorrect"},
        )
        self.assertEqual(blocked.status_code, 429)

    def test_logout_requires_post_and_ends_the_session(self):
        self.client.force_login(self.user)

        self.assertEqual(self.client.get(reverse("deconnexion")).status_code, 405)
        response = self.client.post(reverse("deconnexion"))

        self.assertRedirects(response, reverse("accueil"), fetch_redirect_response=False)
        dashboard_response = self.client.get(reverse("dashboard"))
        self.assertRedirects(
            dashboard_response,
            f"{reverse('admin_login')}?next={reverse('dashboard')}",
            fetch_redirect_response=False,
        )

    def test_profile_mutations_require_post(self):
        self.client.force_login(self.user)

        self.assertEqual(self.client.get(reverse("modifier_profil")).status_code, 405)
        self.assertEqual(self.client.get(reverse("changer_mot_de_passe")).status_code, 405)

    def test_profile_update_cannot_change_account_privileges(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("modifier_profil"),
            {
                "prenom": "Client",
                "nom": "Modifié",
                "email": self.user.email,
                "is_staff": "true",
                "is_superuser": "true",
            },
        )

        self.assertRedirects(response, reverse("profil"), fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)

    def test_password_change_uses_django_password_validators(self):
        self.client.force_login(self.user)
        weak_response = self.client.post(
            reverse("changer_mot_de_passe"),
            {
                "ancien_mdp": self.password,
                "nouveau_mdp": "123456",
                "confirmation_mdp": "123456",
            },
        )
        self.assertRedirects(weak_response, reverse("profil"), fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.password))

        strong_password = "NewAutoLocPass987!"
        strong_response = self.client.post(
            reverse("changer_mot_de_passe"),
            {
                "ancien_mdp": self.password,
                "nouveau_mdp": strong_password,
                "confirmation_mdp": strong_password,
            },
        )
        self.assertRedirects(strong_response, reverse("profil"), fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(strong_password))

    def test_contact_rejects_invalid_email_and_oversized_message(self):
        invalid_email = self.client.post(
            reverse("contact"),
            {"email": "not-an-email", "msg": "Bonjour"},
        )
        self.assertEqual(invalid_email.status_code, 400)

        oversized = self.client.post(
            reverse("contact"),
            {"email": "visitor@example.com", "msg": "x" * 5001},
        )
        self.assertEqual(oversized.status_code, 400)

    def test_contact_form_rate_limits_repeated_submissions(self):
        for index in range(5):
            response = self.client.post(
                reverse("contact"),
                {"email": f"visitor{index}@example.com", "msg": "Bonjour"},
            )
            self.assertEqual(response.status_code, 200)

        blocked = self.client.post(
            reverse("contact"),
            {"email": "visitor6@example.com", "msg": "Bonjour"},
        )
        self.assertEqual(blocked.status_code, 429)

    def test_profile_contains_only_the_authenticated_users_reservations(self):
        from apps.catalogue.models import Reservation, Vehicule

        other_user = User.objects.create_user(
            username="other@example.com",
            email="other@example.com",
            password=self.password,
        )
        vehicle = Vehicule.objects.create(
            categorie="citadine",
            marque="Toyota",
            modele="Client One",
            tarif_jour=100,
            motorisation="Essence",
            places=5,
            annee=2024,
            boite="Manuelle",
            consommation=5,
            transmission="Traction",
            caution=1000,
        )
        other_vehicle = Vehicule.objects.create(
            categorie="citadine",
            marque="Toyota",
            modele="Client Two",
            tarif_jour=100,
            motorisation="Essence",
            places=5,
            annee=2024,
            boite="Manuelle",
            consommation=5,
            transmission="Traction",
            caution=1000,
        )
        Reservation.objects.create(
            utilisateur=self.user,
            vehicule=vehicle,
            date_debut="2027-01-01",
            date_fin="2027-01-03",
        )
        Reservation.objects.create(
            utilisateur=other_user,
            vehicule=other_vehicle,
            date_debut="2027-01-01",
            date_fin="2027-01-03",
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("profil"))

        self.assertContains(response, "Client One")
        self.assertNotContains(response, "Client Two")
