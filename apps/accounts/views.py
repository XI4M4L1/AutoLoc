from django.shortcuts import render

def connexion(request):
    return render(request, 'accounts/connexion.html')

def inscription(request):
    return render(request, 'accounts/inscription.html')

def contact(request):
    return render(request, 'accounts/contact.html')
