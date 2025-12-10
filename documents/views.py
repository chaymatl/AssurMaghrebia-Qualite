# documents/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from .models import DocumentMaghrebia
from .forms import DocumentUploadForm, MultipleDocumentUploadForm
from espace_client.models import ClientMaghrebia


@login_required
def liste_documents(request):
    """Liste tous les documents de l'utilisateur"""
    try:
        client = ClientMaghrebia.objects.get(user=request.user)
        
        if request.user.is_superuser:
            documents = DocumentMaghrebia.objects.select_related('client', 'sinistre', 'police').all()
        else:
            documents = DocumentMaghrebia.objects.filter(client=client).select_related('sinistre', 'police')
        
        # Filtres
        type_doc = request.GET.get('type')
        if type_doc:
            documents = documents.filter(type_document=type_doc)
        
        context = {
            'documents': documents.order_by('-date_upload'),
            'type_choices': DocumentMaghrebia.TYPE_CHOICES,
            'type_selected': type_doc or '',
            'titre_page': 'Mes documents'
        }
        return render(request, 'documents/liste_documents.html', context)
        
    except ClientMaghrebia.DoesNotExist:
        messages.warning(request, "Vous n'êtes pas encore enregistré comme client.")
        return redirect('/')


@login_required
def uploader_document(request):
    """Upload d'un document"""
    try:
        client = ClientMaghrebia.objects.get(user=request.user)
    except ClientMaghrebia.DoesNotExist:
        messages.error(request, "Vous devez être enregistré comme client.")
        return redirect('/')
    
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            document = form.save(commit=False)
            document.client = client
            document.save()
            
            messages.success(request, f"Document '{document.titre}' uploadé avec succès!")
            return redirect('documents:liste_documents')
    else:
        form = DocumentUploadForm(user=request.user)
    
    context = {
        'form': form,
        'titre_page': 'Uploader un document'
    }
    return render(request, 'documents/uploader_document.html', context)


@login_required
def uploader_multiples_documents(request):
    """Upload multiple de documents"""
    try:
        client = ClientMaghrebia.objects.get(user=request.user)
    except ClientMaghrebia.DoesNotExist:
        messages.error(request, "Vous devez être enregistré comme client.")
        return redirect('/')
    
    if request.method == 'POST':
        form = MultipleDocumentUploadForm(request.POST, request.FILES)
        fichiers = request.FILES.getlist('fichiers')
        
        if form.is_valid() and fichiers:
            type_document = form.cleaned_data['type_document']
            description = form.cleaned_data.get('description', '')
            sinistre_id = form.cleaned_data.get('sinistre')
            police_id = form.cleaned_data.get('police')
            
            count = 0
            for fichier in fichiers:
                # Créer un document pour chaque fichier
                DocumentMaghrebia.objects.create(
                    client=client,
                    type_document=type_document,
                    titre=fichier.name,
                    fichier=fichier,
                    description=description,
                    sinistre_id=sinistre_id if sinistre_id else None,
                    police_id=police_id if police_id else None
                )
                count += 1
            
            messages.success(request, f"{count} document(s) uploadé(s) avec succès!")
            return redirect('documents:liste_documents')
    else:
        form = MultipleDocumentUploadForm()
    
    context = {
        'form': form,
        'titre_page': 'Upload multiple de documents'
    }
    return render(request, 'documents/uploader_multiples.html', context)


@login_required
def detail_document(request, pk):
    """Affiche les détails d'un document"""
    document = get_object_or_404(DocumentMaghrebia, pk=pk)
    
    # Vérifier les permissions
    if not request.user.is_superuser and document.client.user != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('documents:liste_documents')
    
    context = {
        'document': document,
        'titre_page': f'Document: {document.titre}'
    }
    return render(request, 'documents/detail_document.html', context)


@login_required
def telecharger_document(request, pk):
    """Télécharge un document"""
    document = get_object_or_404(DocumentMaghrebia, pk=pk)
    
    # Vérifier les permissions
    if not request.user.is_superuser and document.client.user != request.user:
        raise Http404("Document non trouvé")
    
    # Servir le fichier
    try:
        response = FileResponse(
            document.fichier.open('rb'),
            as_attachment=True,
            filename=document.titre
        )
        return response
    except FileNotFoundError:
        messages.error(request, "Fichier introuvable.")
        return redirect('documents:liste_documents')


@login_required
def supprimer_document(request, pk):
    """Supprime un document"""
    document = get_object_or_404(DocumentMaghrebia, pk=pk)
    
    # Vérifier les permissions
    if not request.user.is_superuser and document.client.user != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('documents:liste_documents')
    
    if request.method == 'POST':
        titre = document.titre
        document.delete()
        messages.success(request, f"Document '{titre}' supprimé avec succès.")
        return redirect('documents:liste_documents')
    
    context = {
        'document': document,
        'titre_page': 'Confirmer la suppression'
    }
    return render(request, 'documents/confirmer_suppression.html', context)


@login_required
def verifier_document(request, pk):
    """Marque un document comme vérifié (admin uniquement)"""
    if not request.user.is_superuser:
        messages.error(request, "Accès non autorisé.")
        return redirect('documents:liste_documents')
    
    document = get_object_or_404(DocumentMaghrebia, pk=pk)
    document.est_verifie = True
    from django.utils import timezone
    document.date_verification = timezone.now()
    document.save()
    
    messages.success(request, f"Document '{document.titre}' marqué comme vérifié.")
    return redirect('documents:detail_document', pk=pk)


@login_required
def documents_sinistre(request, sinistre_id):
    """Liste les documents associés à un sinistre"""
    from sinistre.models import Sinistre
    
    sinistre = get_object_or_404(Sinistre, pk=sinistre_id)
    
    # Vérifier les permissions
    if not request.user.is_superuser and sinistre.client != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('sinistre:liste_sinistres')
    
    documents = DocumentMaghrebia.objects.filter(sinistre=sinistre)
    
    context = {
        'documents': documents,
        'sinistre': sinistre,
        'titre_page': f'Documents du sinistre #{sinistre.id}'
    }
    return render(request, 'documents/documents_sinistre.html', context)
