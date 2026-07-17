from django.shortcuts import render
from django.http import JsonResponse
from .models import Vehicule
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from datetime import datetime
from .models import Reservation


def catalogue(request):
    vehicules = Vehicule.objects.all()
    return render(request, 'catalogue/catalogue.html', {'vehicules': vehicules})


def vehicules_json(request):
    """Retourne tous les véhicules en JSON, groupés par catégorie."""
    data = {}
    for v in Vehicule.objects.all():
        data.setdefault(v.categorie, []).append({
            'id': v.id,
            'marque': v.marque,
            'modele': v.modele,
            'img': v.image_src,
            'tarif': v.tarif_jour,
            'motorisation': v.motorisation,
            'places': v.places,
            'annee': v.annee,
            'boite': v.boite,
            'conso': float(v.consommation),
            'transmission': v.transmission,
            'caution': v.caution,
            'statut': v.statut,
        })
    return JsonResponse(data)

@login_required
@require_POST
def reserver(request, vehicule_id):
    vehicule = get_object_or_404(Vehicule, id=vehicule_id)

    date_debut = request.POST.get('date_debut')
    date_fin = request.POST.get('date_fin')

    if not date_debut or not date_fin:
        return JsonResponse({'success': False, 'error': 'Merci de renseigner les deux dates.'}, status=400)

    try:
        d1 = datetime.strptime(date_debut, '%Y-%m-%d').date()
        d2 = datetime.strptime(date_fin, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Format de date invalide.'}, status=400)

    if d2 <= d1:
        return JsonResponse({'success': False, 'error': 'La date de fin doit être après la date de début.'}, status=400)

    if vehicule.statut != 'dispo':
        return JsonResponse({'success': False, 'error': 'Ce véhicule n\'est pas disponible.'}, status=400)

    reservation = Reservation.objects.create(
        utilisateur=request.user,
        vehicule=vehicule,
        date_debut=d1,
        date_fin=d2,
    )

    return JsonResponse({
        'success': True,
        'reservation_id': reservation.id,
        'nombre_jours': reservation.nombre_jours,
        'montant_total': reservation.montant_total,
    })
