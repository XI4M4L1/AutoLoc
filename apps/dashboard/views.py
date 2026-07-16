import json
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Car, Booking, Customer
from django.shortcuts import redirect



def render_page(request, page_template, context=None, title="AutoLoc"):
    """
    Rend soit le contenu seul (requête AJAX, envoyée par dashboard.js),
    soit la page complète avec sidebar/topbar (chargement direct / F5).
    Le titre est renvoyé dans un header HTTP pour que le JS mette à jour
    le <title> et le topbar sans recharger la page.
    """
    context = context or {}
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"

    if is_ajax:
        template = f"dashboard/partials/{page_template}_content.html"
    else:
        template = f"dashboard/{page_template}.html"
        context["page_title"] = title

    context["cars_count"] = Car.objects.count()

    response = render(request, template, context)
    response["X-Page-Title"] = title
    return response


def dashboard(request):
    context = {
        "stats": [
            {"label": "Utilisateurs", "value": "12 540", "delta": "12,5%",
             "positive": True, "variant": "primary", "icon": "car"},
            {"label": "Commandes", "value": "8 320", "delta": "8,1%",
             "positive": True, "variant": "info", "icon": "booking"},
            {"label": "Revenus", "value": "24 800 €", "delta": "15,3%",
             "positive": True, "variant": "success", "icon": "revenue"},
            {"label": "Retours", "value": "142", "delta": "3,2%",
             "positive": False, "variant": "danger", "icon": "return"},
        ],
        "revenue_chart": {
            "labels_json": json.dumps(["Jan", "Fév", "Mar", "Avr", "Mai", "Jun"]),
            "revenue_json": json.dumps([8000, 12500, 19500, 18500, 26500, 23000]),
            "target_json": json.dumps([4500, 8000, 11500, 14000, 17500, 21000]),
            "selected_year": "2026",
        },
        "recent_orders": [],   # remplace par Reservation.objects.select_related(...)... plus tard
        "reservations_count": 0,
    }
    return render_page(request, "dashboard", context, title="Tableau de bord")


def car_list(request):
    query = request.GET.get("q", "").strip()

    cars = Car.objects.all()
    if query:
        from django.db.models import Q
        cars = cars.filter(
            Q(name__icontains=query) |
            Q(brand__icontains=query) |
            Q(category__icontains=query)
        )

    paginator = Paginator(cars, 8)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "cars": page_obj,
        "page_obj": page_obj,
        "query": query,
    }
    return render_page(request, "car_list", context, title="Liste des voitures")

def booking_list(request):

    query = request.GET.get("q", "").strip()

    status = request.GET.get("status", "").strip()

    bookings = Booking.objects.all()
    if status:
        bookings = bookings.filter(status=status)
    if query:
        from django.db.models import Q
        bookings = bookings.filter(
            Q(car__name__icontains=query) |
            Q(customer__user__username__icontains=query) |
            Q(customer__user__first_name__icontains=query) |
            Q(customer__user__last_name__icontains=query)
        )

    paginator = Paginator(bookings, 10)  # 10 réservations par page
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "bookings": page_obj,
        "page_obj": page_obj,
        "query": query
    }
    return render_page(request, "booking_list", context, title="Liste des réservations")

def customer_list(request):
    query = request.GET.get("q", "").strip()
    list_type = request.GET.get("list_type", "").strip()


    customers = Customer.objects.all()
    if list_type == "new":
        customers = customers.order_by("-created_at")[:5]
    if query:
        from django.db.models import Q
        customers = customers.filter(
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query)
        )

    paginator = Paginator(customers, 10)  # 10 clients par page
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "customers": page_obj,
        "page_obj": page_obj,
        "query": query
    }
    return render_page(request, "customer_list", context, title="Liste des clients")


def deleteBooking(request):
    deleteID = request.GET.get("delete_booking", 0)

    if deleteID:
        try:
            booking = Booking.objects.get(id=deleteID)
            booking.delete()
            return redirect("booking_list")
        except Booking.DoesNotExist:
            return redirect("booking_list")
def deleteCustomer(request):
    deleteID = request.GET.get("delete_customer", 0)
    if deleteID:
        try:
            customer = Customer.objects.get(id=deleteID)
            customer.delete()
            return redirect("customer_list")

        except Customer.DoesNotExist:
            return redirect("customer_list")

def placeholder(request):
    return render_page(request, "placeholder", {}, title="Page en construction")


def logout_view(request):
    # Remplace par le vrai logout Django (django.contrib.auth.views.LogoutView)
    # quand l'authentification sera en place.
    return render_page(request, "placeholder", {}, title="Déconnexion")