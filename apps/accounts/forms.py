from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Message


class RegistrationForm(forms.Form):
    nom = forms.CharField(max_length=150)
    prenom = forms.CharField(max_length=150)
    email = forms.EmailField(max_length=254)
    mdp = forms.CharField(max_length=128, strip=False)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if (
            User.objects.filter(email__iexact=email).exists()
            or User.objects.filter(username__iexact=email).exists()
        ):
            raise ValidationError("Un compte existe déjà avec cet email.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("mdp")
        email = cleaned_data.get("email")
        if password and email:
            user = User(
                username=email,
                email=email,
                first_name=cleaned_data.get("prenom", ""),
                last_name=cleaned_data.get("nom", ""),
            )
            validate_password(password, user=user)
        return cleaned_data


class ContactForm(forms.ModelForm):
    email = forms.EmailField(max_length=254)
    contenu = forms.CharField(max_length=5000, strip=True)

    class Meta:
        model = Message
        fields = ("email", "contenu")


class ProfileUpdateForm(forms.Form):
    prenom = forms.CharField(max_length=150)
    nom = forms.CharField(max_length=150)
    email = forms.EmailField(max_length=254)

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if (
            User.objects.filter(email__iexact=email).exclude(pk=self.user.pk).exists()
            or User.objects.filter(username__iexact=email).exclude(pk=self.user.pk).exists()
        ):
            raise ValidationError("Cet email est déjà utilisé par un autre compte.")
        return email


class PasswordChangeForm(forms.Form):
    ancien_mdp = forms.CharField(max_length=128, strip=False)
    nouveau_mdp = forms.CharField(max_length=128, strip=False)
    confirmation_mdp = forms.CharField(max_length=128, strip=False)

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_ancien_mdp(self):
        password = self.cleaned_data["ancien_mdp"]
        if not self.user.check_password(password):
            raise ValidationError("Ancien mot de passe incorrect.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("nouveau_mdp")
        confirmation = cleaned_data.get("confirmation_mdp")
        if password and confirmation and password != confirmation:
            self.add_error("confirmation_mdp", "Les nouveaux mots de passe ne correspondent pas.")
        if password and not self.errors.get("confirmation_mdp"):
            validate_password(password, user=self.user)
        return cleaned_data
