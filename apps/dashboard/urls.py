from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    # Gestion des voitures
    path('voitures/', views.car_list, name='car_list'),
    path('voitures/ajouter/', views.car_add, name='car_add'),
   # path('voitures/categories/', views.placeholder, name='car_categories'),

    path('voitures/categories/', views.category_list, name='car_categories'),
    path('voitures/categories/ajouter/', views.category_add, name='category_add'),
    path('voitures/categories/<int:pk>/supprimer/', views.category_delete, name='category_delete'),
    path('voitures/marques/', views.placeholder, name='car_brands'),

    path('voitures/<int:pk>/modifier/', views.car_edit, name='car_edit'),
    path('voitures/<int:pk>/supprimer/', views.car_delete, name='car_delete'),

    # Réservations
    path('reservations/', views.booking_list, name='booking_list'),
    path('reservations/en-attente/', views.booking_list, name='booking_pending'),
    path('reservations/confirmées/', views.booking_list, name='booking_confirmed'),
    path('reservations/terminées/', views.booking_list, name='booking_done'),
    path('reservations/annulées/', views.booking_list, name='booking_cancelled'),
    # path('reservations/<int:pk>/', views.placeholder, name='booking_detail'),
    # path('reservations/<int:pk>/modifier/', views.placeholder, name='booking_edit'),
    path('reservations/valider/', views.confirmBooking, name='booking_confirm'),
    path('reservations/supprimer/', views.deleteBooking, name='booking_delete'),

    # Clients
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/nouveaux/', views.customer_list, name='customer_new'),
    path('customers/supprimer/', views.deleteCustomer, name='customer_delete'),

    # Statistiques
    path('statistiques/revenus/', views.stats_revenue, name='stats_revenue'),
    path('statistiques/locations/', views.stats_rentals, name='stats_rentals'),
]