# assurmaghrebia/urls.py
from django.contrib import admin
from django.urls import path, include
from sinistre.views import accueil
from django.contrib.auth import views as auth_views
from . import views  # ← Assure-toi d'importer les vues locales
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Page d'accueil
    path('', accueil, name='accueil'),
    
    # À propos → appel direct à la vue, PAS include()
    path('a-propos/', views.a_propos, name='a_propos'),
    
    # Espace client 
    path('espace-client/', include('espace_client.urls')),  
    
    # Sinistres
    path('sinistres/', include('sinistre.urls')),
    
    # Authentification
    path('accounts/', include('django.contrib.auth.urls')),
]

# Servir les fichiers média en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)