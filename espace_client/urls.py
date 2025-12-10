from django.urls import path
from . import views
from . import devis_views

app_name = 'espace_client'
urlpatterns = [
    # Polices
    path('polices/', views.liste_polices, name='liste_polices'),
    path('polices/ajouter/', views.ajouter_police, name='ajouter_police'),
    path('polices/<int:pk>/modifier/', views.modifier_police, name='modifier_police'),
    path('polices/<int:pk>/supprimer/', views.supprimer_police, name='supprimer_police'),
    path('dashboard/', views.dashboard_polices, name='dashboard_polices'),
    
    # Clients
    path('clients/', views.liste_clients, name='liste_clients'),
    path('clients/ajouter/', views.ajouter_client, name='ajouter_client'),
    path('clients/<int:pk>/modifier/', views.modifier_client, name='modifier_client'),
    path('clients/<int:pk>/supprimer/', views.supprimer_client, name='supprimer_client'),
    path('inscription/', views.inscription, name='inscription'),
    
    # Devis
    path('devis/', devis_views.liste_devis, name='liste_devis'),
    path('devis/creer/', devis_views.creer_devis, name='creer_devis'),
    path('devis/demander/', devis_views.demander_devis, name='demander_devis'),
    path('devis/<int:pk>/', devis_views.detail_devis, name='detail_devis'),
    path('devis/<int:pk>/telecharger/', devis_views.telecharger_devis_pdf, name='telecharger_devis_pdf'),
    path('devis/<int:pk>/regenerer/', devis_views.regenerer_devis_pdf, name='regenerer_devis_pdf'),
    path('devis/<int:pk>/accepter/', devis_views.accepter_devis, name='accepter_devis'),
    path('devis/<int:pk>/convertir/', devis_views.convertir_devis_en_police, name='convertir_devis_en_police'),
]