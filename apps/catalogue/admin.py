from django.contrib import admin
from config.admin_site import autoloc_admin_site
from .models import Vehicule, Reservation


@admin.register(Vehicule, site=autoloc_admin_site)
class VehiculeAdmin(admin.ModelAdmin):
    list_display = ('marque', 'modele', 'categorie', 'tarif_jour', 'statut')
    list_filter = ('categorie', 'statut', 'boite')
    search_fields = ('marque', 'modele')


@admin.register(Reservation, site=autoloc_admin_site)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'vehicule', 'date_debut', 'date_fin', 'statut')
    list_filter = ('statut',)
