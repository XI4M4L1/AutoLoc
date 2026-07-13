from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    # Gestion des voitures
    path('voitures/', views.car_list, name='car_list'),
    path('voitures/ajouter/', views.placeholder, name='car_add'),
    path('voitures/categories/', views.placeholder, name='car_categories'),
    path('voitures/marques/', views.placeholder, name='car_brands'),

    # Réservations
    path('reservations/', views.placeholder, name='reservation_list'),
    path('reservations/en-attente/', views.placeholder, name='reservation_pending'),
    path('reservations/confirmees/', views.placeholder, name='reservation_confirmed'),
    path('reservations/terminees/', views.placeholder, name='reservation_done'),
    path('reservations/annulees/', views.placeholder, name='reservation_cancelled'),
    path('reservations/<int:pk>/', views.placeholder, name='reservation_detail'),
    path('reservations/<int:pk>/modifier/', views.placeholder, name='reservation_edit'),
    path('reservations/<int:pk>/supprimer/', views.placeholder, name='reservation_delete'),

    # Clients
    path('clients/', views.placeholder, name='client_list'),
    path('clients/nouveaux/', views.placeholder, name='client_new'),

    # Statistiques
    path('statistiques/revenus/', views.placeholder, name='stats_revenue'),
    path('statistiques/locations/', views.placeholder, name='stats_rentals'),
]