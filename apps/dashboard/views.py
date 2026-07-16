import json
from datetime import timedelta

from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count, Avg, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone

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


def stats_revenue(request):
    period = request.GET.get("period", "90")
    bookings = Booking.objects.exclude(status="cancelled")

    if period != "all":
        try:
            days = int(period)
            start = timezone.now().date() - timedelta(days=days)
            bookings = bookings.filter(start_date__gte=start)
        except ValueError:
            pass

    total_revenue = bookings.aggregate(total=Sum("price"))["total"] or 0
    total_bookings = bookings.count()
    avg_booking = bookings.aggregate(avg=Avg("price"))["avg"] or 0

    monthly = (
        bookings
        .annotate(month=TruncMonth("start_date"))
        .values("month")
        .annotate(total=Sum("price"))
        .order_by("month")
    )
    chart_labels = [m["month"].strftime("%b %Y") for m in monthly if m["month"]]
    chart_values = [float(m["total"]) for m in monthly if m["month"]]

    bookings_list = bookings.select_related("customer__user", "car").order_by("-start_date")
    paginator = Paginator(bookings_list, 15)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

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


def stats_rentals(request):
    customers = (
        Customer.objects
        .annotate(
            nb_reservations=Count("booking"),
            total_spent=Sum("booking__price"),
        )
        .filter(nb_reservations__gt=0)
        .order_by("-nb_reservations", "-total_spent")
    )

    paginator = Paginator(customers, 15)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "customers": page_obj,
        "page_obj": page_obj,
    }
    return render_page(request, "locations", context, title="Clients fidèles")