from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import Message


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

        User.objects.create_user(
            username=email,
            email=email,
            password=mdp,
            first_name=prenom,
            last_name=nom,
        )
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
