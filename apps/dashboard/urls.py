from django.urls import path
from .decorators import admin_required
from . import views


def admin_path(route, view, name):
    return path(route, admin_required(view), name=name)


urlpatterns = [
    admin_path('', views.dashboard, name='dashboard'),
    admin_path('logout/', views.logout_view, name='logout'),

    # Gestion des voitures
    admin_path('voitures/', views.car_list, name='car_list'),
    admin_path('voitures/ajouter/', views.car_add, name='car_add'),
   # path('voitures/categories/', views.placeholder, name='car_categories'),

    admin_path('voitures/categories/', views.category_list, name='car_categories'),
    admin_path('voitures/categories/ajouter/', views.category_add, name='category_add'),
    admin_path('voitures/categories/<int:pk>/supprimer/', views.category_delete, name='category_delete'),
    admin_path('voitures/marques/', views.placeholder, name='car_brands'),

    admin_path('voitures/<int:pk>/modifier/', views.car_edit, name='car_edit'),
    admin_path('voitures/<int:pk>/supprimer/', views.car_delete, name='car_delete'),

    # Réservations
    admin_path('reservations/', views.booking_list, name='booking_list'),
    admin_path('reservations/en-attente/', views.booking_list, name='booking_pending'),
    admin_path('reservations/confirmées/', views.booking_list, name='booking_confirmed'),
    admin_path('reservations/terminées/', views.booking_list, name='booking_done'),
    admin_path('reservations/annulées/', views.booking_list, name='booking_cancelled'),
    # path('reservations/<int:pk>/', views.placeholder, name='booking_detail'),
    # path('reservations/<int:pk>/modifier/', views.placeholder, name='booking_edit'),
    admin_path('reservations/valider/', views.confirmBooking, name='booking_confirm'),
    admin_path('reservations/supprimer/', views.deleteBooking, name='booking_delete'),

    # Clients
    admin_path('customers/', views.customer_list, name='customer_list'),
    admin_path('customers/nouveaux/', views.customer_list, name='customer_new'),
    admin_path('customers/supprimer/', views.deleteCustomer, name='customer_delete'),

    # Statistiques
    admin_path('statistiques/revenus/', views.stats_revenue, name='stats_revenue'),
    admin_path('statistiques/locations/', views.stats_rentals, name='stats_rentals'),
]