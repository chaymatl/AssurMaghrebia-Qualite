# documents/urls.py
from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.liste_documents, name='liste_documents'),
    path('uploader/', views.uploader_document, name='uploader_document'),
    path('uploader-multiples/', views.uploader_multiples_documents, name='uploader_multiples'),
    path('<int:pk>/', views.detail_document, name='detail_document'),
    path('<int:pk>/telecharger/', views.telecharger_document, name='telecharger_document'),
    path('<int:pk>/supprimer/', views.supprimer_document, name='supprimer_document'),
    path('<int:pk>/verifier/', views.verifier_document, name='verifier_document'),
    path('sinistre/<int:sinistre_id>/', views.documents_sinistre, name='documents_sinistre'),
]
