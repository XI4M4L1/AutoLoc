from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class Vehicule(models.Model):
    CATEGORIE_CHOICES = [
        ('citadine', 'Citadine'),
        ('berline', 'Berline'),
        ('suv', '4x4'),
        ('sportive', 'Sportive'),
        ('utilitaire', 'Utilitaire'),
    ]
    BOITE_CHOICES = [
        ('Manuelle', 'Manuelle'),
        ('Automatique', 'Automatique'),
    ]
    STATUT_CHOICES = [
        ('dispo', 'Disponible'),
        ('reserve', 'Réservé'),
        ('entretien', 'En entretien'),
    ]

    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES)
    marque = models.CharField(max_length=50)
    modele = models.CharField(max_length=50)
    image = models.CharField(max_length=200, blank=True, help_text="Nom du fichier, ex: citroen_c3.jpg")
    image_url = models.URLField(blank=True, help_text="URL externe (optionnel, pour les voitures ajoutées via l'admin)")
    tarif_jour = models.PositiveIntegerField(help_text="Tarif par jour en MGA")
    motorisation = models.CharField(max_length=30)
    places = models.PositiveSmallIntegerField()
    annee = models.PositiveSmallIntegerField()
    boite = models.CharField(max_length=20, choices=BOITE_CHOICES)
    consommation = models.DecimalField(max_digits=4, decimal_places=1, help_text="L/100km")
    transmission = models.CharField(max_length=30)
    caution = models.PositiveIntegerField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='dispo')

    def __str__(self):
        return f"{self.marque} {self.modele}"

    @property
    def image_src(self):
        """Retourne l'URL d'affichage : externe si définie, sinon le fichier local avec le bon chemin."""
        if self.image_url:
            return self.image_url
        if self.image:
            from django.templatetags.static import static
            return static(f'image_catalogue/{self.image}')
        return ''


class Reservation(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('annulee', 'Annulée'),
        ('terminee', 'Terminée'),
    ]

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    vehicule = models.ForeignKey(Vehicule, on_delete=models.CASCADE, related_name='reservations')
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.utilisateur} → {self.vehicule} ({self.date_debut} → {self.date_fin})"

    def clean(self):
        super().clean()
        if self.date_debut and self.date_fin and self.date_fin <= self.date_debut:
            raise ValidationError({"date_fin": "La date de fin doit être après la date de début."})

        if self.vehicule_id and self.date_debut and self.date_fin and self.statut in {
            "en_attente",
            "confirmee",
        }:
            overlaps = type(self).objects.filter(
                vehicule_id=self.vehicule_id,
                statut__in=("en_attente", "confirmee"),
                date_debut__lt=self.date_fin,
                date_fin__gt=self.date_debut,
            ).exclude(pk=self.pk).exists()
            if overlaps:
                raise ValidationError({"date_debut": "Le véhicule est déjà réservé sur ces dates."})

    @property
    def nombre_jours(self):
        return (self.date_fin - self.date_debut).days

    @property
    def montant_total(self):
        return self.nombre_jours * self.vehicule.tarif_jour