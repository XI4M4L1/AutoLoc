from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import Message
from apps.dashboard.models import Customer



def inscription(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        email = request.POST.get('email')
        mdp = request.POST.get('mdp')

        if not all([nom, prenom, email, mdp]):
            messages.error(request, "Tous les champs sont obligatoires.")
            return render(request, 'accounts/inscription.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Un compte existe déjà avec cet email.")
            return render(request, 'accounts/inscription.html')

        user = User.objects.create_user(
            username=email,
            email=email,
            password=mdp,
            first_name=prenom,
            last_name=nom,
        )
        Customer.objects.create(user=user)
        messages.success(request, "Compte créé avec succès, vous pouvez vous connecter.")
        return redirect('connexion')

    return render(request, 'accounts/inscription.html')


def connexion(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        mdp = request.POST.get('mdp')

        user = authenticate(request, username=email, password=mdp)
        if user is not None:
            login(request, user)
            return redirect('/')  # à remplacer par la vraie page d'accueil plus tard
        else:
            messages.error(request, "Email ou mot de passe incorrect.")
            return render(request, 'accounts/connexion.html')

    return render(request, 'accounts/connexion.html')


def contact(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        msg = request.POST.get('msg')

        if not all([email, msg]):
            messages.error(request, "Merci de remplir tous les champs.")
            return render(request, 'accounts/contact.html')

        Message.objects.create(email=email, contenu=msg)
        messages.success(request, "Message envoyé, merci !")
        return render(request, 'accounts/contact.html')

    return render(request, 'accounts/contact.html')

from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash, logout
from django.contrib.auth.hashers import check_password
from apps.catalogue.models import Reservation


@login_required
def profil(request):
    reservations = Reservation.objects.filter(utilisateur=request.user).select_related('vehicule').order_by('-date_creation')
    return render(request, 'accounts/profil.html', {
        'reservations': reservations,
    })


@login_required
def modifier_profil(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('prenom', user.first_name)
        user.last_name = request.POST.get('nom', user.last_name)
        nouvel_email = request.POST.get('email')

        if nouvel_email and nouvel_email != user.email:
            if User.objects.filter(email=nouvel_email).exclude(id=user.id).exists():
                messages.error(request, "Cet email est déjà utilisé par un autre compte.")
                return redirect('profil')
            user.email = nouvel_email
            user.username = nouvel_email  # on garde username = email, comme à l'inscription

        user.save()
        messages.success(request, "Profil mis à jour avec succès.")
    return redirect('profil')


@login_required
def changer_mot_de_passe(request):
    if request.method == 'POST':
        ancien = request.POST.get('ancien_mdp')
        nouveau = request.POST.get('nouveau_mdp')
        confirmation = request.POST.get('confirmation_mdp')

        if not check_password(ancien, request.user.password):
            messages.error(request, "Ancien mot de passe incorrect.")
            return redirect('profil')

        if nouveau != confirmation:
            messages.error(request, "Les nouveaux mots de passe ne correspondent pas.")
            return redirect('profil')

        if len(nouveau) < 6:
            messages.error(request, "Le mot de passe doit contenir au moins 6 caractères.")
            return redirect('profil')

        request.user.set_password(nouveau)
        request.user.save()
        update_session_auth_hash(request, request.user)  # évite la déconnexion automatique
        messages.success(request, "Mot de passe modifié avec succès.")
    return redirect('profil')


def deconnexion(request):
    logout(request)
    messages.success(request, "Vous avez été déconnecté.")
    return redirect('accueil')
