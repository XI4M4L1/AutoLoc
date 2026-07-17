from django import forms
from .models import Category
from apps.catalogue.models import Vehicule


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        labels = {"name": "Nom de la catégorie"}
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-input", "placeholder": "Ex: Citadine, SUV, Sport..."
            }),
        }


class VehiculeForm(forms.ModelForm):
    class Meta:
        model = Vehicule
        fields = ["marque", "modele", "categorie", "tarif_jour", "statut", "image_url",
                  "motorisation", "places", "annee", "boite", "consommation", "transmission", "caution"]
        labels = {
            "marque": "Marque",
            "modele": "Nom du modèle",
            "categorie": "Catégorie",
            "tarif_jour": "Prix par jour (Ar)",
            "statut": "Statut",
            "image_url": "URL de l'image (optionnel)",
            "motorisation": "Motorisation",
            "places": "Places",
            "annee": "Année",
            "boite": "Boîte",
            "consommation": "Consommation (L/100km)",
            "transmission": "Transmission",
            "caution": "Caution (Ar)",
        }
        widgets = {
            "marque": forms.TextInput(attrs={"class": "form-input", "placeholder": "Ex: Peugeot"}),
            "modele": forms.TextInput(attrs={"class": "form-input", "placeholder": "Ex: 208"}),
            "categorie": forms.Select(attrs={"class": "form-select"}),
            "tarif_jour": forms.NumberInput(attrs={"class": "form-input"}),
            "statut": forms.Select(attrs={"class": "form-select"}),
            "image_url": forms.URLInput(attrs={"class": "form-input", "placeholder": "https://..."}),
            "motorisation": forms.TextInput(attrs={"class": "form-input"}),
            "places": forms.NumberInput(attrs={"class": "form-input"}),
            "annee": forms.NumberInput(attrs={"class": "form-input"}),
            "boite": forms.Select(attrs={"class": "form-select"}),
            "consommation": forms.NumberInput(attrs={"class": "form-input", "step": "0.1"}),
            "transmission": forms.TextInput(attrs={"class": "form-input"}),
            "caution": forms.NumberInput(attrs={"class": "form-input"}),
        }