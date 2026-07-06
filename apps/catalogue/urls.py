from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogue, name='catalogue'),
    path('api/vehicules/', views.vehicules_json, name='vehicules_json'),
    path('reserver/<int:vehicule_id>/', views.reserver, name='reserver'),
]
