import hashlib

from django.core.cache import cache
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, update_session_auth_hash, logout
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST
from .forms import ContactForm, PasswordChangeForm, ProfileUpdateForm, RegistrationForm
from apps.dashboard.decorators import is_authorized_admin
from apps.dashboard.models import Customer
from apps.catalogue.models import Reservation


LOGIN_ATTEMPT_LIMIT = 5
LOGIN_ATTEMPT_WINDOW = 15 * 60
CONTACT_ATTEMPT_LIMIT = 5
CONTACT_ATTEMPT_WINDOW = 60 * 60


def _rate_limit_key(scope, value):
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return f"autoloc:{scope}:{digest}"


def _increment_counter(key, timeout):
    if cache.add(key, 1, timeout=timeout):
        return 1
    try:
        return cache.incr(key)
    except ValueError:
        cache.add(key, 1, timeout=timeout)
        return 1


def _login_attempt_key(request, email):
    remote_addr = request.META.get("REMOTE_ADDR", "")
    return _rate_limit_key("login", f"{remote_addr}:{email.strip().lower()}")


@require_http_methods(["GET", "POST"])
def inscription(request):
    if request.user.is_authenticated:
        return redirect("profil")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user = User.objects.create_user(
                username=data["email"],
                email=data["email"],
                password=data["mdp"],
                first_name=data["prenom"],
                last_name=data["nom"],
            )
            Customer.objects.create(user=user)
            messages.success(request, "Compte créé. Vous pouvez maintenant vous connecter.")
            return redirect("connexion")
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(request, error)

    return render(request, "accounts/inscription.html")


@require_http_methods(["GET", "POST"])
def connexion(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        mdp = request.POST.get('mdp')
        if len(email) > 254 or not mdp or len(mdp) > 128:
            messages.error(request, "Email ou mot de passe incorrect.")
            return render(request, 'accounts/connexion.html')

        attempt_key = _login_attempt_key(request, email)
        if cache.get(attempt_key, 0) >= LOGIN_ATTEMPT_LIMIT:
            messages.error(request, "Trop de tentatives. Réessayez dans quelques minutes.")
            return render(request, 'accounts/connexion.html', status=429)

        user = authenticate(request, username=email, password=mdp) if email and mdp else None
        if user is not None:
            login(request, user)
            cache.delete(attempt_key)
            next_url = request.POST.get('next', '')
            if (
                is_authorized_admin(user)
                and next_url
                and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                )
            ):
                return redirect(next_url)
            if (
                next_url
                and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                )
                and not next_url.startswith('/dashboard/')
            ):
                return redirect(next_url)
            return redirect('accueil')
        else:
            _increment_counter(attempt_key, LOGIN_ATTEMPT_WINDOW)
            messages.error(request, "Email ou mot de passe incorrect.")
            return render(request, 'accounts/connexion.html')

    return render(request, 'accounts/connexion.html')


@require_http_methods(["GET", "POST"])
def admin_connexion(request):
    next_url = request.POST.get("next") or request.GET.get("next", "")
    if len(next_url) > 2048:
        next_url = ""
    dashboard_url = reverse("dashboard")
    if (
        not next_url.startswith(dashboard_url)
        or not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        )
    ):
        next_url = dashboard_url

    if request.user.is_authenticated:
        if is_authorized_admin(request.user):
            return redirect(next_url)
        return redirect("accueil")

    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("mdp")
        if len(email) > 254 or not password or len(password) > 128:
            messages.error(request, "Identifiants administrateur incorrects.")
            return render(request, "accounts/admin_connexion.html", {"next_url": next_url})
        attempt_key = _login_attempt_key(request, email)
        if cache.get(attempt_key, 0) >= LOGIN_ATTEMPT_LIMIT:
            messages.error(request, "Trop de tentatives. Réessayez dans quelques minutes.")
            return render(
                request,
                "accounts/admin_connexion.html",
                {"next_url": next_url},
                status=429,
            )
        user = authenticate(request, username=email, password=password) if email and password else None
        if user is not None and is_authorized_admin(user):
            cache.delete(attempt_key)
            login(request, user)
            return redirect(next_url)
        _increment_counter(attempt_key, LOGIN_ATTEMPT_WINDOW)
        messages.error(request, "Identifiants administrateur incorrects.")

    return render(request, "accounts/admin_connexion.html", {"next_url": next_url})


@require_http_methods(["GET", "POST"])
def contact(request):
    if request.method == 'POST':
        remote_addr = request.META.get("REMOTE_ADDR", "")
        attempt_key = _rate_limit_key("contact", remote_addr)
        if cache.get(attempt_key, 0) >= CONTACT_ATTEMPT_LIMIT:
            messages.error(request, "Trop de messages envoyés. Réessayez plus tard.")
            return render(request, 'accounts/contact.html', status=429)

        form = ContactForm({
            "email": request.POST.get("email", "").strip(),
            "contenu": request.POST.get("msg", ""),
        })
        if form.is_valid():
            form.save()
            _increment_counter(attempt_key, CONTACT_ATTEMPT_WINDOW)
            messages.success(request, "Message envoyé, merci !")
            return render(request, 'accounts/contact.html')
        messages.error(request, "Veuillez vérifier l'adresse email et le contenu du message.")
        return render(request, 'accounts/contact.html', status=400)

    return render(request, 'accounts/contact.html')

@login_required
def profil(request):
    reservations = Reservation.objects.filter(utilisateur=request.user).select_related('vehicule').order_by('-date_creation')
    return render(request, 'accounts/profil.html', {
        'reservations': reservations,
    })


@login_required
@require_POST
def modifier_profil(request):
    form = ProfileUpdateForm(request.POST, user=request.user)
    if not form.is_valid():
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(request, error)
        return redirect('profil')

    user = request.user
    user.first_name = form.cleaned_data["prenom"]
    user.last_name = form.cleaned_data["nom"]
    user.email = form.cleaned_data["email"]
    user.username = form.cleaned_data["email"]
    user.save(update_fields=["first_name", "last_name", "email", "username"])
    messages.success(request, "Profil mis à jour avec succès.")
    return redirect('profil')


@login_required
@require_POST
def changer_mot_de_passe(request):
    form = PasswordChangeForm(request.POST, user=request.user)
    if not form.is_valid():
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(request, error)
        return redirect('profil')

    request.user.set_password(form.cleaned_data["nouveau_mdp"])
    request.user.save(update_fields=["password"])
    update_session_auth_hash(request, request.user)
    messages.success(request, "Mot de passe modifié avec succès.")
    return redirect('profil')


@require_POST
def deconnexion(request):
    logout(request)
    messages.success(request, "Vous avez été déconnecté.")
    return redirect('accueil')
