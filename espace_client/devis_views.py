"""
Vues pour la gestion des devis.

Ce module gère tout le cycle de vie d'un devis :
1. Demande de devis par le client
2. Création et calcul par l'admin
3. Génération du PDF
4. Acceptation par le client
5. Conversion en police d'assurance par l'admin
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, HttpResponse
from django.core.files.base import ContentFile
from .devis_models import Devis
from .devis_forms import DevisForm, DevisClientForm
from .models import ClientMaghrebia, PoliceMaghrebia
from .pdf_generator import DevisPDFGenerator
from django.utils import timezone
import os


@login_required
def liste_devis(request):
    """Liste tous les devis"""
    if request.user.is_superuser:
        devis_list = Devis.objects.select_related('client').all()
    else:
        try:
            client = ClientMaghrebia.objects.get(user=request.user)
            devis_list = Devis.objects.filter(client=client)
        except ClientMaghrebia.DoesNotExist:
            devis_list = []
            messages.warning(request, "Vous n'êtes pas encore enregistré comme client.")
    
    context = {
        'devis_list': devis_list,
        'titre_page': 'Liste des devis'
    }
    return render(request, 'espace_client/liste_devis.html', context)


@login_required
def creer_devis(request):
    """Création d'un nouveau devis (admin uniquement)"""
    if not request.user.is_superuser:
        messages.error(request, "Accès non autorisé.")
        return redirect('espace_client:liste_devis')
    
    if request.method == 'POST':
        form = DevisForm(request.POST)
        if form.is_valid():
            devis = form.save(commit=False)
            # Sauvegarder d'abord pour générer le numéro de devis, les dates et calculs
            devis.save()
            
            # Générer le PDF automatiquement
            pdf_generator = DevisPDFGenerator(devis)
            pdf_path = f'devis/devis_{devis.numero_devis}.pdf'
            full_path = os.path.join('media', pdf_path)
            
            # Créer le répertoire si nécessaire
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # Générer le PDF
            pdf_generator.generate(full_path)
            
            # Mettre à jour le chemin du PDF
            devis.fichier_pdf = pdf_path
            devis.save()
            
            messages.success(request, f"Devis {devis.numero_devis} créé avec succès!")
            return redirect('espace_client:detail_devis', pk=devis.pk)
    else:
        form = DevisForm()
    
    context = {
        'form': form,
        'titre_page': 'Créer un devis'
    }
    return render(request, 'espace_client/form_devis.html', context)


@login_required
def demander_devis(request):
    """Permet à un client de demander un devis"""
    try:
        client = ClientMaghrebia.objects.get(user=request.user)
    except ClientMaghrebia.DoesNotExist:
        messages.error(request, "Vous devez être enregistré comme client pour demander un devis.")
        return redirect('/')
    
    if request.method == 'POST':
        form = DevisClientForm(request.POST)
        if form.is_valid():
            devis = form.save(commit=False)
            devis.client = client
            devis.statut = 'brouillon'
            
            # Prime par défaut (sera ajustée par l'admin)
            devis.prime_mensuelle = 0
            devis.save()
            
            messages.success(request, "Votre demande de devis a été envoyée. Vous recevrez une réponse sous 48h.")
            return redirect('espace_client:liste_devis')
    else:
        form = DevisClientForm()
    
    context = {
        'form': form,
        'titre_page': 'Demander un devis'
    }
    return render(request, 'espace_client/demander_devis.html', context)


@login_required
def detail_devis(request, pk):
    """Affiche les détails d'un devis"""
    devis = get_object_or_404(Devis, pk=pk)
    
    # Vérifier les permissions
    if not request.user.is_superuser and devis.client.user != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('espace_client:liste_devis')
    
    context = {
        'devis': devis,
        'titre_page': f'Devis {devis.numero_devis}'
    }
    return render(request, 'espace_client/detail_devis.html', context)


@login_required
def telecharger_devis_pdf(request, pk):
    """Télécharge le PDF d'un devis"""
    devis = get_object_or_404(Devis, pk=pk)
    
    # Vérifier les permissions
    if not request.user.is_superuser and devis.client.user != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('espace_client:liste_devis')
    
    if not devis.fichier_pdf:
        messages.error(request, "Le PDF n'est pas encore généré.")
        return redirect('espace_client:detail_devis', pk=pk)
    
    # Servir le fichier PDF
    response = FileResponse(
        devis.fichier_pdf.open('rb'),
        content_type='application/pdf'
    )
    response['Content-Disposition'] = f'attachment; filename="devis_{devis.numero_devis}.pdf"'
    return response


@login_required
def regenerer_devis_pdf(request, pk):
    """Régénère le PDF d'un devis (admin uniquement)"""
    if not request.user.is_superuser:
        messages.error(request, "Accès non autorisé.")
        return redirect('espace_client:liste_devis')
    
    devis = get_object_or_404(Devis, pk=pk)
    
    # Générer le PDF
    pdf_generator = DevisPDFGenerator(devis)
    pdf_path = f'devis/devis_{devis.numero_devis}.pdf'
    full_path = os.path.join('media', pdf_path)
    
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    pdf_generator.generate(full_path)
    
    devis.fichier_pdf = pdf_path
    devis.save()
    
    messages.success(request, "PDF régénéré avec succès!")
    return redirect('espace_client:detail_devis', pk=pk)


@login_required
def accepter_devis(request, pk):
    """Accepte un devis et peut créer une police"""
    devis = get_object_or_404(Devis, pk=pk)
    
    # Vérifier les permissions
    if not request.user.is_superuser and devis.client.user != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('espace_client:liste_devis')
    
    if request.method == 'POST':
        devis.statut = 'accepte'
        devis.save()
        messages.success(request, "Devis accepté!")
        return redirect('espace_client:detail_devis', pk=pk)
    
    return render(request, 'espace_client/accepter_devis.html', {'devis': devis})


@login_required
def convertir_devis_en_police(request, pk):
    """Convertit un devis accepté en police d'assurance (admin uniquement)"""
    if not request.user.is_superuser:
        messages.error(request, "Accès non autorisé.")
        return redirect('espace_client:liste_devis')
    
    devis = get_object_or_404(Devis, pk=pk)
    
    if devis.statut != 'accepte':
        messages.error(request, "Seuls les devis acceptés peuvent être convertis en police.")
        return redirect('espace_client:detail_devis', pk=pk)
    
    if devis.police_creee:
        messages.warning(request, "Une police a déjà été créée à partir de ce devis.")
        return redirect('espace_client:liste_polices')
    
    if request.method == 'POST':
        # Créer la police
        import uuid
        numero_police = f"MA-{timezone.now().year}-{str(uuid.uuid4().hex[:6]).upper()}"
        
        police = PoliceMaghrebia.objects.create(
            client=devis.client,
            numero_police=numero_police,
            type_assurance=devis.type_assurance,
            date_effet=timezone.now().date(),
            date_expiration=timezone.now().date() + timezone.timedelta(days=365),
            prime_mensuelle=devis.prime_mensuelle,
            est_active=True
        )
        
        # Lier le devis à la police
        devis.police_creee = police
        devis.save()
        
        messages.success(request, f"Police {police.numero_police} créée avec succès!")
        return redirect('espace_client:liste_polices')
    
    context = {
        'devis': devis,
        'titre_page': 'Convertir en police'
    }
    return render(request, 'espace_client/convertir_devis.html', context)
