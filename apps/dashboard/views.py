import json
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from .forms import CarForm, CategoryForm
from .models import Car, Category, Booking, Customer



def render_page(request, page_template, context=None, title="AutoLoc"):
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
            {"label": "Commandes", "value": "320", "delta": "8,1%",
             "positive": True, "variant": "info", "icon": "booking"},
            {"label": "Revenus", "value": "24 800 000 Ar", "delta": "15,3%",
             "positive": True, "variant": "success", "icon": "revenue"},
            {"label": "Location", "value": "0", "delta": "3,2%",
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

    bookings = Booking.objects.all()

    paginator = Paginator(bookings, 10)  # 10 réservations par page
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "bookings": page_obj,
        "page_obj": page_obj,
    }
    return render_page(request, "booking_list", context, title="Liste des réservations")

def customer_list(request):
    customers = Customer.objects.all()

    paginator = Paginator(customers, 10)  # 10 clients par page
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "customers": page_obj,
        "page_obj": page_obj
    }
    return render_page(request, "customer_list", context, title="Liste des clients")

def placeholder(request):
    return render_page(request, "placeholder", {}, title="Page en construction")


def logout_view(request):
    # eto zany le logout 
    return render_page(request, "placeholder", {}, title="Déconnexion")

def car_add(request):
    if request.method == "POST":
        form = CarForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("car_list")
        
    else:
        form = CarForm()

    return render_page(request, "car_add", {"form": form}, title="Ajouter une voiture")

def category_list(request):
    categories = Category.objects.all()
    context = {"categories": categories}
    return render_page(request, "category_list", context, title="Catégories")


def category_add(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("car_categories")
    else:
        form = CategoryForm()
    return render_page(request, "category_add", {"form": form}, title="Ajouter une catégorie")


def category_delete(request, pk):
    if request.method == "POST":
        Category.objects.filter(pk=pk).delete()
    return redirect("car_categories")


def car_edit(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == "POST":
        form = CarForm(request.POST, instance=car)
        if form.is_valid():
            form.save()
            return redirect("car_list")
    else:
        form = CarForm(instance=car)

    return render_page(
        request, "car_edit", {"form": form, "car": car},
        title="Modifier une voiture"
    )


def car_delete(request, pk):
    if request.method == "POST":
        Car.objects.filter(pk=pk).delete()
    return redirect("car_list")