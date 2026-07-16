from django import forms
from .models import Car, Category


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


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["name", "brand", "category", "price_per_day", "status", "image_url"]
        labels = {
            "name": "Nom du modèle",
            "brand": "Marque",
            "category": "Catégorie",
            "price_per_day": "Prix par jour (Ar)",
            "status": "Statut",
            "image_url": "URL de l'image",
        }
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-input", "placeholder": "Ex: Peugeot 208"
            }),
            "brand": forms.TextInput(attrs={
                "class": "form-input", "placeholder": "Ex: Peugeot"
            }),
            "price_per_day": forms.NumberInput(attrs={
                "class": "form-input", "placeholder": "0.00", "step": "0.01"
            }),
            "status": forms.Select(attrs={"class": "form-select"}),
            "image_url": forms.URLInput(attrs={
                "class": "form-input", "placeholder": "https://..."
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Transforme le champ texte "category" en liste déroulante
        # basée sur les catégories existantes dans la table Category.
        choices = [("", "— Choisir une catégorie —")] + list(
            Category.objects.values_list("name", "name")
        )
        self.fields["category"] = forms.ChoiceField(
            choices=choices,
            required=False,
            label="Catégorie",
            widget=forms.Select(attrs={"class": "form-select"}),
        )