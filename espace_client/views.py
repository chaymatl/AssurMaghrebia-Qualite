"""
Vues pour la gestion de l'espace client (Clients et Polices).

Ce module contient les vues pour :
- Lister les polices (Admin & Client)
- Gérer les polices (Admin uniquement)
- Gérer les clients (Admin uniquement)
- Inscription des nouveaux clients
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from django.contrib.auth.models import User
from .models import PoliceMaghrebia, ClientMaghrebia
from .forms import PoliceForm, ClientRegistrationForm
from django.contrib.auth import login

def superuser_required(view_func):
    """
    Décorateur personnalisé pour restreindre l'accès aux superutilisateurs (Admins).
    Si l'utilisateur n'est pas admin, il est redirigé vers la page de connexion.
    """
    return user_passes_test(
        lambda u: u.is_superuser,
        login_url='/',
        redirect_field_name=None
    )(view_func)



@login_required
def liste_polices(request):
    if request.user.is_superuser:
        polices = PoliceMaghrebia.objects.select_related('client').all()
        titre = _("Toutes les polices d'assurance")
    else:
        try:
            client = ClientMaghrebia.objects.get(user=request.user)
            polices = PoliceMaghrebia.objects.filter(client=client)
        except ClientMaghrebia.DoesNotExist:
            polices = []
            messages.warning(request, _("Vous n’êtes pas encore enregistré comme client AssurMaghrebia."))
        titre = _("Mes polices d'assurance")
    return render(request, 'espace_client/polices.html', {'polices': polices, 'titre_page': titre})


@superuser_required
def ajouter_police(request):
    if request.method == "POST":
        form = PoliceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("La police a été ajoutée avec succès."))
            return redirect("espace_client:liste_polices")
    else:
        form = PoliceForm()
    return render(request, "espace_client/form_police.html", {
        "form": form,
        "titre": _("Ajouter une police d'assurance")
    })


@superuser_required
def modifier_police(request, pk):
    police = get_object_or_404(PoliceMaghrebia, pk=pk)
    if request.method == "POST":
        form = PoliceForm(request.POST, instance=police)
        if form.is_valid():
            form.save()
            messages.success(request, _("La police a été modifiée avec succès."))
            return redirect("espace_client:liste_polices")
    else:
        form = PoliceForm(instance=police)
    return render(request, "espace_client/form_police.html", {
        "form": form,
        "titre": _("Modifier la police #%(id)s") % {'id': police.id}
    })


@superuser_required
def supprimer_police(request, pk):
    police = get_object_or_404(PoliceMaghrebia, pk=pk)
    if request.method == "POST":
        police.delete()
        messages.success(request, _("La police a été supprimée avec succès."))
        return redirect("espace_client:liste_polices")
    return render(request, "espace_client/confirm_delete.html", {
        "police": police,
        "titre": _("Confirmer la suppression")
    })


@login_required
def dashboard_polices(request):
    if request.user.is_superuser:
        base_queryset = PoliceMaghrebia.objects.select_related('client').all()
    else:
        try:
            client = ClientMaghrebia.objects.get(user=request.user)
            base_queryset = PoliceMaghrebia.objects.filter(client=client)
        except ClientMaghrebia.DoesNotExist:
            base_queryset = PoliceMaghrebia.objects.none()

    # Filtres
    numero = request.GET.get('numero')
    type_assurance = request.GET.get('type')
    statut = request.GET.get('statut')
    date_effet = request.GET.get('date_effet')
    date_expiration = request.GET.get('expiration')

    polices = base_queryset
    if numero:
        polices = polices.filter(numero_police__icontains=numero)
    if type_assurance:
        polices = polices.filter(type_assurance=type_assurance)
    if statut == 'active':
        polices = polices.filter(est_active=True)
    elif statut == 'expirée':
        polices = polices.filter(est_active=False)
    if date_effet:
        polices = polices.filter(date_effet=date_effet)
    if date_expiration:
        polices = polices.filter(date_expiration=date_expiration)

    context = {
        'polices': polices.order_by('-date_effet'),
        'numero': numero or '',
        'type_assurance': type_assurance or '',
        'statut': statut or '',
        'date_effet': date_effet or '',
        'date_expiration': date_expiration or '',
        'type_choices': PoliceMaghrebia.TYPE_CHOICES,
        'is_admin': request.user.is_superuser,
    }
    return render(request, 'espace_client/dashboard_polices.html', context)


@superuser_required
def liste_clients(request):
    clients = ClientMaghrebia.objects.select_related('user').all()
    return render(request, 'espace_client/liste_clients.html', {
        'clients': clients,
        'titre_page': _("Liste des clients")
    })


@superuser_required
def ajouter_client(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        cin = request.POST.get('cin', '').strip()
        telephone = request.POST.get('telephone', '').strip()
        adresse = request.POST.get('adresse', '').strip()

        if User.objects.filter(email=email).exists():
            messages.error(request, _("Un utilisateur avec cet e-mail existe déjà."))
        else:
            user = User.objects.create_user(
                username=email,
                email=email,
                password='Assur@123',  # Mot de passe temporaire
                first_name=first_name,
                last_name=last_name
            )
            ClientMaghrebia.objects.create(
                user=user,
                cin=cin,
                telephone=telephone,
                adresse=adresse
            )
            messages.success(request, _("Le client a été ajouté avec succès."))
            return redirect("espace_client:liste_clients")
    
    return render(request, "espace_client/ajouter_client.html", {
        'titre_page': _("Ajouter un client")
    })


@superuser_required
def modifier_client(request, pk):
    client = get_object_or_404(ClientMaghrebia, pk=pk)
    if request.method == "POST":
        user = client.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.username = user.email  # Garantir la cohérence
        user.save()

        client.cin = request.POST.get('cin', client.cin)
        client.telephone = request.POST.get('telephone', client.telephone)
        client.adresse = request.POST.get('adresse', client.adresse)
        client.save()

        messages.success(request, _("Le client a été modifié avec succès."))
        return redirect("espace_client:liste_clients")
    
    return render(request, "espace_client/modifier_client.html", {
        'client': client,
        'titre_page': _("Modifier le client")
    })


@superuser_required
def supprimer_client(request, pk):
    client = get_object_or_404(ClientMaghrebia, pk=pk)
    if request.method == "POST":
        user = client.user
        client.delete()
        user.delete()
        messages.success(request, _("Le client a été supprimé avec succès."))
        return redirect("espace_client:liste_clients")
    
    return render(request, "espace_client/confirm_delete_client.html", {
        'client': client,
        'titre_page': _("Confirmer la suppression du client")
    })


def inscription(request):
    if request.user.is_authenticated:
        return redirect('espace_client:dashboard_polices')

    if request.method == 'POST':
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            # Créer l'utilisateur
            user = User.objects.create_user(
                username=form.cleaned_data['email'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            
            # Créer le client
            client = form.save(commit=False)
            client.user = user
            client.save()

            # Connecter l'utilisateur
            login(request, user)
            
            messages.success(request, _("Inscription réussie ! Bienvenue."))
            return redirect('espace_client:dashboard_polices')
    else:
        form = ClientRegistrationForm()

    return render(request, 'registration/inscription.html', {
        'form': form,
        'titre_page': _("Inscription")
    })