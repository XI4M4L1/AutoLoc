from django.core.management.base import BaseCommand
from apps.catalogue.models import Vehicule


VEHICULES_DATA = {
    "citadine": [
        {"marque": "Citroën", "modele": "C3", "img": "citroen_c3.jpg", "tarif": 100000, "motorisation": "Essence", "places": 4, "annee": 2015, "boite": "Manuelle", "conso": 5.0, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Renault", "modele": "Clio", "img": "clio_4.jpg", "tarif": 120000, "motorisation": "Essence", "places": 4, "annee": 2013, "boite": "Manuelle", "conso": 5.0, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Peugeot", "modele": "208", "img": "208_hybride.jpg", "tarif": 150000, "motorisation": "Hybride", "places": 4, "annee": 2023, "boite": "Automatique", "conso": 3.5, "transmission": "2 roues motrices", "caution": 1000000, "statut": "reserve"},
        {"marque": "Toyota", "modele": "Yaris", "img": "yaris_hybride.jpg", "tarif": 150000, "motorisation": "Hybride", "places": 4, "annee": 2023, "boite": "Automatique", "conso": 4.2, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Fiat", "modele": "500", "img": "fiat_500.jpg", "tarif": 135000, "motorisation": "Essence", "places": 4, "annee": 2020, "boite": "Manuelle", "conso": 5.0, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Hyundai", "modele": "i10", "img": "i10.jpg", "tarif": 90000, "motorisation": "Essence", "places": 4, "annee": 2020, "boite": "Manuelle", "conso": 5.1, "transmission": "2 roues motrices", "caution": 1000000, "statut": "entretien"},
        {"marque": "Volkswagen", "modele": "Polo", "img": "polo.jpg", "tarif": 150000, "motorisation": "Essence", "places": 4, "annee": 2015, "boite": "Manuelle", "conso": 5.5, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Dacia", "modele": "Sandero", "img": "dacia_sandero.jpg", "tarif": 110000, "motorisation": "Essence", "places": 4, "annee": 2015, "boite": "Manuelle", "conso": 5.8, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
    ],
    "berline": [
        {"marque": "Peugeot", "modele": "508", "img": "508.jpg", "tarif": 190000, "motorisation": "Diesel", "places": 5, "annee": 2016, "boite": "Automatique", "conso": 5.3, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Volkswagen", "modele": "Passat", "img": "passat.jpg", "tarif": 200000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 5.6, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Skoda", "modele": "Octavia", "img": "octavia.jpg", "tarif": 200000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Manuelle", "conso": 5.1, "transmission": "2 roues motrices", "caution": 1000000, "statut": "reserve"},
        {"marque": "Renault", "modele": "Talisman", "img": "talisman.jpg", "tarif": 200000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 5.4, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Audi", "modele": "A6 Break", "img": "a6.jpg", "tarif": 250000, "motorisation": "Hybride", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 4.8, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "BMW", "modele": "330E Touring", "img": "330e_touring.jpg", "tarif": 225000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 5.9, "transmission": "2 roues motrices", "caution": 1000000, "statut": "entretien"},
        {"marque": "Audi", "modele": "A4 Break", "img": "a4.jpg", "tarif": 220000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 5.7, "transmission": "4 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Mercedes", "modele": "Classe C 300DE", "img": "classe_c_300de.jpg", "tarif": 300000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 6.0, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
    ],
    "suv": [
        {"marque": "Volkswagen", "modele": "Amarok", "img": "amarok.jpg", "tarif": 350000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 5.9, "transmission": "4x4", "caution": 1000000, "statut": "dispo"},
        {"marque": "Range Rover", "modele": "Velar", "img": "range_rover_velar.jpg", "tarif": 370000, "motorisation": "Hybride", "places": 5, "annee": 2023, "boite": "Automatique", "conso": 5.7, "transmission": "4x4", "caution": 1000000, "statut": "dispo"},
        {"marque": "Toyota", "modele": "Hilux", "img": "toyota_hilux.jpg", "tarif": 350000, "motorisation": "Hybride", "places": 5, "annee": 2019, "boite": "Automatique", "conso": 5.5, "transmission": "4x4", "caution": 1000000, "statut": "reserve"},
        {"marque": "Ford", "modele": "F-150", "img": "f-150.jpg", "tarif": 400000, "motorisation": "Essence", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 6.2, "transmission": "4x4", "caution": 1000000, "statut": "dispo"},
        {"marque": "Mitsubishi", "modele": "Triton", "img": "triton.jpg", "tarif": 310000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 5.8, "transmission": "4x4", "caution": 1000000, "statut": "dispo"},
        {"marque": "Toyota", "modele": "Fortuner", "img": "fortuner.jpg", "tarif": 380000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Manuelle", "conso": 6.5, "transmission": "4x4", "caution": 1000000, "statut": "entretien"},
        {"marque": "Nissan", "modele": "Navara", "img": "navara.jpg", "tarif": 300000, "motorisation": "Diesel", "places": 5, "annee": 2015, "boite": "Automatique", "conso": 5.6, "transmission": "4x4", "caution": 1000000, "statut": "dispo"},
        {"marque": "Jeep", "modele": "Wrangler", "img": "jeep_wrangler.jpg", "tarif": 400000, "motorisation": "Diesel", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 6.4, "transmission": "4x4", "caution": 1000000, "statut": "dispo"},
    ],
    "sportive": [
        {"marque": "BMW", "modele": "M3 F80", "img": "m3f80.jpg", "tarif": 500000, "motorisation": "Essence", "places": 4, "annee": 2020, "boite": "Manuelle", "conso": 6.5, "transmission": "propulsion", "caution": 1000000, "statut": "dispo"},
        {"marque": "Volkswagen", "modele": "Golf 7R", "img": "golf7.jpg", "tarif": 450000, "motorisation": "Essence", "places": 4, "annee": 2018, "boite": "Manuelle", "conso": 6.8, "transmission": "4 roues motrices", "caution": 1000000, "statut": "reserve"},
        {"marque": "Mitsubishi", "modele": "Evo X", "img": "evo_x.jpg", "tarif": 500000, "motorisation": "Essence", "places": 4, "annee": 2012, "boite": "Manuelle", "conso": 7.0, "transmission": "4 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Audi", "modele": "RS 5", "img": "rs5.jpg", "tarif": 550000, "motorisation": "Essence", "places": 5, "annee": 2020, "boite": "Automatique", "conso": 7.2, "transmission": "4 roues motrices", "caution": 1000000, "statut": "entretien"},
        {"marque": "Ford", "modele": "Mustang", "img": "mustang.jpg", "tarif": 800000, "motorisation": "Essence", "places": 2, "annee": 2020, "boite": "Manuelle", "conso": 6.9, "transmission": "propulsion", "caution": 3000000, "statut": "dispo"},
        {"marque": "Subaru", "modele": "Impreza", "img": "impreza.jpg", "tarif": 500000, "motorisation": "Essence", "places": 4, "annee": 2013, "boite": "Manuelle", "conso": 8.2, "transmission": "4 roues motrices", "caution": 1200000, "statut": "dispo"},
        {"marque": "Mercedes", "modele": "190E EVO2", "img": "190e.jpg", "tarif": 600000, "motorisation": "Essence", "places": 4, "annee": 2000, "boite": "Manuelle", "conso": 6.5, "transmission": "4 roues motrices", "caution": 2000000, "statut": "dispo"},
        {"marque": "Honda", "modele": "Civic Type R", "img": "civic.jpg", "tarif": 490000, "motorisation": "Essence", "places": 4, "annee": 2020, "boite": "Manuelle", "conso": 8.5, "transmission": "4 roues motrices", "caution": 1000000, "statut": "entretien"},
    ],
    "utilitaire": [
        {"marque": "Renault", "modele": "Trafic", "img": "trafic.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 3, "annee": 2020, "boite": "Manuelle", "conso": 7.5, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Citroën", "modele": "Jumpy", "img": "jympy.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 3, "annee": 2020, "boite": "Manuelle", "conso": 7.3, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Peugeot", "modele": "Expert", "img": "expert.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 3, "annee": 2020, "boite": "Manuelle", "conso": 7.4, "transmission": "2 roues motrices", "caution": 1000000, "statut": "reserve"},
        {"marque": "Ford", "modele": "Transit Custom", "img": "transit.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 3, "annee": 2020, "boite": "Manuelle", "conso": 7.8, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Fiat", "modele": "Ducato", "img": "ducato.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 3, "annee": 2020, "boite": "Manuelle", "conso": 8.5, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Renault", "modele": "Master", "img": "master.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 3, "annee": 2020, "boite": "Manuelle", "conso": 8.7, "transmission": "2 roues motrices", "caution": 1000000, "statut": "entretien"},
        {"marque": "Mercedes", "modele": "Vito", "img": "vito.jpg", "tarif": 440000, "motorisation": "Diesel", "places": 6, "annee": 2020, "boite": "Automatique", "conso": 7.9, "transmission": "2 roues motrices", "caution": 1000000, "statut": "dispo"},
        {"marque": "Volkswagen", "modele": "Transporter", "img": "transporter.jpg", "tarif": 450000, "motorisation": "Diesel", "places": 6, "annee": 2020, "boite": "Manuelle", "conso": 8.0, "transmission": "2 roues motrices", "caution": 1050000, "statut": "dispo"},
    ],
}


class Command(BaseCommand):
    help = "Insère les véhicules du catalogue dans la base de données"

    def handle(self, *args, **options):
        if Vehicule.objects.exists():
            self.stdout.write(self.style.WARNING("Des véhicules existent déjà. Suppression avant réinsertion..."))
            Vehicule.objects.all().delete()

        total = 0
        for categorie, vehicules in VEHICULES_DATA.items():
            for v in vehicules:
                Vehicule.objects.create(
                    categorie=categorie,
                    marque=v["marque"],
                    modele=v["modele"],
                    image=v["img"],
                    tarif_jour=v["tarif"],
                    motorisation=v["motorisation"],
                    places=v["places"],
                    annee=v["annee"],
                    boite=v["boite"],
                    consommation=v["conso"],
                    transmission=v["transmission"],
                    caution=v["caution"],
                    statut=v["statut"],
                )
                total += 1

        self.stdout.write(self.style.SUCCESS(f"{total} véhicules insérés avec succès."))
