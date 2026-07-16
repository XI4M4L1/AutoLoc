from django.contrib import admin
from .models import Vehicule, Reservation


@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
    list_display = ('marque', 'modele', 'categorie', 'tarif_jour', 'statut')
    list_filter = ('categorie', 'statut', 'boite')
    search_fields = ('marque', 'modele')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'vehicule', 'date_debut', 'date_fin', 'statut')
    list_filter = ('statut',)
