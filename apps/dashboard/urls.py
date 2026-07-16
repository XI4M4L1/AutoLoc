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