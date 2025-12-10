from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import User

from .models import Sinistre
from .forms import SinistreForm


@login_required
def liste_sinistres(request):
    if request.user.is_superuser:
        sinistres = Sinistre.objects.all()
        template = "sinistre/liste_admin.html"
    else:
        sinistres = Sinistre.objects.filter(client=request.user)
        template = "sinistre/liste.html"

    # --- Calcul des statistiques ---
    total = sinistres.count()
    en_attente = sinistres.filter(statut=Sinistre.StatutChoices.EN_ATTENTE).count()
    en_cours = sinistres.filter(statut=Sinistre.StatutChoices.EN_COURS).count()
    traites = sinistres.filter(statut=Sinistre.StatutChoices.CLOS).count()
    refuses = sinistres.filter(statut=Sinistre.StatutChoices.REFUSE).count()

    return render(request, template, {
        "sinistres": sinistres.order_by('-date_declaration'),
        "titre_page": _("Mes sinistres"),
        "stats": {
            "total": total,
            "en_attente": en_attente,
            "en_cours": en_cours,
            "traites": traites,
            "refuses": refuses,
        }
    })


@login_required
def declarer_sinistre(request):
    if request.method == "POST":
        form = SinistreForm(request.POST)
        if form.is_valid():
            sinistre = form.save(commit=False)
            sinistre.client = request.user
            sinistre.save()
            messages.success(request, _("Votre sinistre a été déclaré avec succès."))
            return redirect("sinistre:liste_sinistres")
    else:
        form = SinistreForm()
    
    return render(request, "sinistre/declarer.html", {
        "form": form,
        "titre_page": _("Déclarer un sinistre")
    })


@login_required
def detail_sinistre(request, pk):
    sinistre = get_object_or_404(Sinistre, pk=pk)
    if not (request.user.is_superuser or sinistre.client == request.user):
        raise PermissionDenied

    if request.method == "POST":
        sinistre.titre = request.POST.get('titre', sinistre.titre)
        try:
            client_id = int(request.POST.get('client'))
            sinistre.client = User.objects.get(pk=client_id)
        except (ValueError, TypeError, User.DoesNotExist):
            messages.error(request, _("Client invalide."))
            return render(request, "sinistre/detail.html", {
                "sinistre": sinistre,
                "users": User.objects.all(),
                "type_choices": Sinistre.TypeSinistreChoices.choices,
                "statut_choices": Sinistre.StatutChoices.choices,
                "titre_page": _("Détails du sinistre #%(id)s") % {'id': sinistre.id}
            })

        sinistre.type_sinistre = request.POST.get('type_sinistre', sinistre.type_sinistre)
        sinistre.statut = request.POST.get('statut', sinistre.statut)
        sinistre.description = request.POST.get('description', sinistre.description)

        # Montants
        try:
            montant_demande = request.POST.get('montant_demande')
            sinistre.montant_demande = float(montant_demande) if montant_demande else None
        except (ValueError, TypeError):
            sinistre.montant_demande = None

       

        # Date
        from django.utils import timezone
        date_str = request.POST.get('date_declaration')
        if date_str:
            try:
                naive_date = timezone.datetime.fromisoformat(date_str)
                if timezone.is_naive(naive_date):
                    sinistre.date_declaration = timezone.make_aware(naive_date)
                else:
                    sinistre.date_declaration = naive_date
            except (ValueError, TypeError):
                messages.error(request, _("Date invalide."))
                return render(request, "sinistre/detail.html", {
                    "sinistre": sinistre,
                    "users": User.objects.all(),
                    "type_choices": Sinistre.TypeSinistreChoices.choices,
                    "statut_choices": Sinistre.StatutChoices.choices,
                    "titre_page": _("Détails du sinistre #%(id)s") % {'id': sinistre.id}
                })

        sinistre.save()
        messages.success(request, _("Les modifications ont été sauvegardées."))
        return redirect("sinistre:liste_sinistres")

    return render(request, "sinistre/detail.html", {
        "sinistre": sinistre,
        "users": User.objects.all(),
        "type_choices": Sinistre.TypeSinistreChoices.choices,
        "statut_choices": Sinistre.StatutChoices.choices,
        "titre_page": _("Détails du sinistre #%(id)s") % {'id': sinistre.id}
    })


# ✅ --- Dashboard avec filtres : date, type, titre, statut ---
@login_required
def dashboard_sinistres(request):
    if request.user.is_superuser:
        base_queryset = Sinistre.objects.all()
    else:
        base_queryset = Sinistre.objects.filter(client=request.user)

    date_filter = request.GET.get('date')
    type_filter = request.GET.get('type')
    titre_filter = request.GET.get('titre')
    statut_filter = request.GET.get('statut')  # ✅ ajouté

    sinistres = base_queryset

    if date_filter:
        sinistres = sinistres.filter(date_declaration__date=date_filter)
    if type_filter:
        sinistres = sinistres.filter(type_sinistre=type_filter)
    if titre_filter:
        sinistres = sinistres.filter(titre__icontains=titre_filter)
    if statut_filter:  # ✅ ajouté
        sinistres = sinistres.filter(statut=statut_filter)

    context = {
        'sinistres': sinistres.order_by('-date_declaration'),
        'date_filter': date_filter or '',
        'type_filter': type_filter or '',
        'titre_filter': titre_filter or '',
        'statut_filter': statut_filter or '',  # ✅ ajouté
        'type_choices': Sinistre.TypeSinistreChoices.choices,
        'statut_choices': Sinistre.StatutChoices.choices,  # ✅ ajouté
    }

    return render(request, 'sinistre/dashboard.html', context)


def accueil(request):
    return render(request, 'acceuil.html') 