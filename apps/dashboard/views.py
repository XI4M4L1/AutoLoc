import json
from datetime import timedelta
from collections import defaultdict

from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count, Avg, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import VehiculeForm, CategoryForm
from .models import Category, Customer
from apps.catalogue.models import Vehicule, Reservation


def render_page(request, page_template, context=None, title="AutoLoc"):
    context = context or {}
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"

    if is_ajax:
        template = f"dashboard/partials/{page_template}_content.html"
    else:
        template = f"dashboard/{page_template}.html"
        context["page_title"] = title

    context["cars_count"] = Vehicule.objects.count()

    response = render(request, template, context)
    response["X-Page-Title"] = title
    return response


@require_GET
def dashboard(request):
    total_revenue = sum(r.montant_total for r in Reservation.objects.exclude(statut="annulee"))
    context = {
        "stats": [
            {"label": "Utilisateurs", "value": Customer.objects.count(), "delta": "12,5%",
             "positive": True, "variant": "primary", "icon": "car"},
            {"label": "Réservations", "value": Reservation.objects.count(), "delta": "8,1%",
             "positive": True, "variant": "info", "icon": "booking"},
            {"label": "Revenus", "value": f"{total_revenue:,.0f} Ar".replace(",", " "), "delta": "15,3%",
             "positive": True, "variant": "success", "icon": "revenue"},
            {"label": "Véhicules", "value": Vehicule.objects.count(), "delta": "3,2%",
             "positive": True, "variant": "danger", "icon": "return"},
        ],
        "revenue_chart": {
            "labels_json": json.dumps(["Jan", "Fév", "Mar", "Avr", "Mai", "Jun"]),
            "revenue_json": json.dumps([8000, 12500, 19500, 18500, 26500, 23000]),
            "target_json": json.dumps([4500, 8000, 11500, 14000, 17500, 21000]),
            "selected_year": "2026",
        },
        "recent_orders": [],
        "reservations_count": Reservation.objects.count(),
    }
    return render_page(request, "dashboard", context, title="Tableau de bord")


@require_GET
def car_list(request):
    query = request.GET.get("q", "").strip()
    cars = Vehicule.objects.all()
    if query:
        cars = cars.filter(
            Q(marque__icontains=query) |
            Q(modele__icontains=query) |
            Q(categorie__icontains=query)
        )
    paginator = Paginator(cars, 8)
    page_obj = paginator.get_page(request.GET.get("page", 1))
    context = {"cars": page_obj, "page_obj": page_obj, "query": query}
    return render_page(request, "car_list", context, title="Liste des voitures")


@require_http_methods(["GET", "POST"])
def car_add(request):
    if request.method == "POST":
        form = VehiculeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("car_list")
    else:
        form = VehiculeForm()
    return render_page(request, "car_add", {"form": form}, title="Ajouter une voiture")


@require_http_methods(["GET", "POST"])
def car_edit(request, pk):
    car = get_object_or_404(Vehicule, pk=pk)
    if request.method == "POST":
        form = VehiculeForm(request.POST, instance=car)
        if form.is_valid():
            form.save()
            return redirect("car_list")
    else:
        form = VehiculeForm(instance=car)
    return render_page(request, "car_edit", {"form": form, "car": car}, title="Modifier une voiture")


@require_POST
def car_delete(request, pk):
    Vehicule.objects.filter(pk=pk).delete()
    return redirect("car_list")


@require_GET
def category_list(request):
    categories = Category.objects.all()
    context = {"categories": categories}
    return render_page(request, "category_list", context, title="Catégories")


@require_http_methods(["GET", "POST"])
def category_add(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("car_categories")
    else:
        form = CategoryForm()
    return render_page(request, "category_add", {"form": form}, title="Ajouter une catégorie")


@require_POST
def category_delete(request, pk):
    Category.objects.filter(pk=pk).delete()
    return redirect("car_categories")


@require_GET
def booking_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    bookings = Reservation.objects.select_related("utilisateur", "vehicule").order_by("-date_creation")
    if status:
        bookings = bookings.filter(statut=status)
    if query:
        bookings = bookings.filter(
            Q(vehicule__marque__icontains=query) |
            Q(vehicule__modele__icontains=query) |
            Q(utilisateur__username__icontains=query) |
            Q(utilisateur__first_name__icontains=query) |
            Q(utilisateur__last_name__icontains=query)
        )

    paginator = Paginator(bookings, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))
    context = {"bookings": page_obj, "page_obj": page_obj, "query": query}
    return render_page(request, "booking_list", context, title="Liste des réservations")


@require_POST
@transaction.atomic
def confirmBooking(request):
    """Valide une réservation en attente et passe le véhicule en statut 'reserve'."""
    confirmID = request.POST.get("confirm_booking")
    if confirmID:
        reservation = Reservation.objects.filter(id=confirmID).select_related("vehicule").first()
        if reservation and reservation.statut == "en_attente":
            overlaps = Reservation.objects.filter(
                vehicule=reservation.vehicule,
                statut="confirmee",
                date_debut__lt=reservation.date_fin,
                date_fin__gt=reservation.date_debut,
            ).exclude(pk=reservation.pk).exists()
            if overlaps:
                messages.error(request, "Une autre réservation confirmée chevauche ces dates.")
            else:
                reservation.statut = "confirmee"
                reservation.save(update_fields=["statut"])
                reservation.vehicule.statut = "reserve"
                reservation.vehicule.save(update_fields=["statut"])
    return redirect("booking_list")


@require_POST
def deleteBooking(request):
    """Supprime une réservation. Si elle était confirmée, le véhicule redevient disponible."""
    deleteID = request.POST.get("delete_booking")
    if deleteID:
        reservation = Reservation.objects.filter(id=deleteID).select_related("vehicule").first()
        if reservation:
            was_confirmed = reservation.statut == "confirmee"
            vehicule = reservation.vehicule
            reservation.delete()

            if was_confirmed and vehicule.statut == "reserve":
                vehicule.statut = "dispo"
                vehicule.save()
    return redirect("booking_list")


@require_GET
def customer_list(request):
    query = request.GET.get("q", "").strip()
    list_type = request.GET.get("list_type", "").strip()

    customers = Customer.objects.select_related("user").all()
    if list_type == "new":
        customers = customers.order_by("-created_at")[:5]
    if query:
        customers = customers.filter(
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query)
        )

    paginator = Paginator(customers, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))
    context = {"customers": page_obj, "page_obj": page_obj, "query": query}
    return render_page(request, "customer_list", context, title="Liste des clients")


@require_POST
def deleteCustomer(request):
    deleteID = request.POST.get("delete_customer")
    if deleteID:
        Customer.objects.filter(id=deleteID).delete()
    return redirect("customer_list")


@require_GET
def placeholder(request):
    return render_page(request, "placeholder", {}, title="Page en construction")


@require_POST
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect("accueil")


@require_GET
def stats_revenue(request):
    period = request.GET.get("period", "90")
    bookings = Reservation.objects.exclude(statut="annulee")

    if period != "all":
        try:
            days = int(period)
            start = timezone.now().date() - timedelta(days=days)
            bookings = bookings.filter(date_debut__gte=start)
        except ValueError:
            pass

    total_revenue = sum(b.montant_total for b in bookings)
    total_bookings = bookings.count()
    avg_booking = total_revenue / total_bookings if total_bookings else 0

    monthly_totals = defaultdict(float)
    for b in bookings:
        key = b.date_debut.strftime("%b %Y")
        monthly_totals[key] += b.montant_total

    chart_labels = list(monthly_totals.keys())
    chart_values = list(monthly_totals.values())

    bookings_list = bookings.select_related("utilisateur", "vehicule").order_by("-date_debut")
    paginator = Paginator(bookings_list, 15)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "total_revenue": total_revenue,
        "total_bookings": total_bookings,
        "avg_booking": avg_booking,
        "chart_labels_json": json.dumps(chart_labels),
        "chart_values_json": json.dumps(chart_values),
        "bookings": page_obj,
        "page_obj": page_obj,
        "current_period": period,
    }
    return render_page(request, "revenue", context, title="Revenus")


@require_GET
def stats_rentals(request):
    customers = (
        Customer.objects
        .annotate(nb_reservations=Count("user__reservations"))
        .filter(nb_reservations__gt=0)
        .order_by("-nb_reservations")
    )
    customers_data = []
    for c in customers:
        reservations = Reservation.objects.filter(utilisateur=c.user)
        total_spent = sum(r.montant_total for r in reservations)
        customers_data.append({
            "full_name": c.full_name,
            "nb_reservations": c.nb_reservations,
            "total_spent": total_spent,
        })

    paginator = Paginator(customers_data, 15)
    page_obj = paginator.get_page(request.GET.get("page", 1))
    context = {"customers": page_obj, "page_obj": page_obj}
    return render_page(request, "locations", context, title="Clients fidèles")