"""
Configuration de l'interface d'administration Django pour AssurMaghrebia

Ce fichier configure l'affichage et les actions disponibles dans l'admin Django pour :
- Les clients (ClientMaghrebia)
- Les polices d'assurance (PoliceMaghrebia)
- Les devis (Devis)

Fonctionnalités principales :
- Affichage personnalisé des listes
- Actions en masse (changer statuts, convertir devis en police, etc.)
- Filtres et recherche avancée
- Interface moderne avec badges colorés
"""

from django.contrib import admin
from .models import ClientMaghrebia, PoliceMaghrebia
from .devis_models import Devis
from .pdf_generator import DevisPDFGenerator
from django.utils.html import format_html
import os



@admin.register(ClientMaghrebia)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('user', 'cin', 'telephone')
    search_fields = ('user__username', 'cin', 'telephone')  # Permet la recherche
    list_filter = ('user',)  # Optionnel, mais utile si beaucoup de clients
    ordering = ('user__username',)  # Trie par défaut


@admin.register(PoliceMaghrebia)
class PoliceAdmin(admin.ModelAdmin):
    list_display = ('numero_police', 'client', 'type_assurance', 'date_expiration', 'est_active')
    list_filter = ('type_assurance', 'est_active', 'date_expiration')
    search_fields = ('numero_police', 'client__cin', 'client__user__username')  # Recherche avancée
    list_editable = ('est_active',)  # Permet d'éditer directement depuis la liste
    ordering = ('-date_expiration',)  # Trie par date d'expiration la plus proche
    autocomplete_fields = ('client',)  # Meilleure UX si beaucoup de clients



@admin.register(Devis)
class DevisAdmin(admin.ModelAdmin):
    list_display = [
        'numero_devis',
        'client',
        'type_assurance',
        'prime_mensuelle',
        'statut_badge',
        'date_creation',
        'jours_restants_display',
        'a_une_police'
    ]
    list_filter = [
        'statut',
        'type_assurance',
        'date_creation',
        'date_validite'
    ]
    search_fields = [
        'numero_devis',
        'client__user__email',
        'client__user__first_name',
        'client__user__last_name',
        'client__cin'
    ]
    readonly_fields = [
        'numero_devis',
        'date_creation',
        'prime_annuelle',
        'est_valide',
        'jours_restants'
    ]
    list_per_page = 20
    date_hierarchy = 'date_creation'
    
    fieldsets = (
        ('📋 Référence', {
            'fields': ('numero_devis', 'client', 'statut')
        }),
        ('🏷️ Type d\'assurance', {
            'fields': ('type_assurance',)
        }),
        ('🚗 Détails Véhicule (Auto)', {
            'fields': ('marque_vehicule', 'modele_vehicule', 'annee_vehicule', 'puissance_fiscale'),
            'classes': ('collapse',),
            'description': 'Remplir uniquement pour les assurances auto'
        }),
        ('🏠 Détails Habitation', {
            'fields': ('surface_habitation', 'valeur_mobilier'),
            'classes': ('collapse',),
            'description': 'Remplir uniquement pour les assurances habitation'
        }),
        ('🏥 Détails Santé', {
            'fields': ('nombre_beneficiaires', 'age_assure_principal'),
            'classes': ('collapse',),
            'description': 'Remplir uniquement pour les assurances santé'
        }),
        ('💰 Tarification', {
            'fields': ('prime_mensuelle', 'prime_annuelle', 'franchise'),
            'description': 'La prime annuelle est calculée automatiquement (prime mensuelle × 12)'
        }),
        ('✅ Garanties', {
            'fields': ('garanties',),
            'description': 'Détaillez les garanties incluses dans ce devis'
        }),
        ('📅 Dates & Validité', {
            'fields': ('date_creation', 'date_validite', 'est_valide', 'jours_restants'),
            'description': 'Le devis est valable 30 jours par défaut'
        }),
        ('📄 Fichier PDF', {
            'fields': ('fichier_pdf',),
            'classes': ('collapse',)
        }),
        ('📝 Notes', {
            'fields': ('observations',),
            'classes': ('collapse',)
        }),
        ('📜 Police Associée', {
            'fields': ('police_creee',),
            'classes': ('collapse',),
            'description': 'Police créée à partir de ce devis (rempli automatiquement)'
        }),
    )
    
    actions = [
        'marquer_brouillon',
        'marquer_envoye', 
        'marquer_accepte',
        'marquer_refuse',
        'generer_pdf',
        'convertir_en_police'
    ]
    
    def statut_badge(self, obj):
        """Affiche le statut avec une couleur"""
        colors = {
            'brouillon': '#6c757d',  # Gris
            'envoye': '#0d6efd',     # Bleu
            'accepte': '#198754',    # Vert
            'refuse': '#dc3545',     # Rouge
            'expire': '#ffc107'      # Jaune
        }
        color = colors.get(obj.statut, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_statut_display()
        )
    statut_badge.short_description = "Statut"
    
    def jours_restants_display(self, obj):
        """Affiche les jours restants avec une couleur"""
        jours = obj.jours_restants
        if jours > 7:
            color = 'green'
        elif jours > 0:
            color = 'orange'
        else:
            color = 'red'
        return format_html('<span style="color: {}; font-weight: bold;">{} jours</span>', color, jours)
    jours_restants_display.short_description = "Validité restante"
    
    def a_une_police(self, obj):
        """Indique si une police a été créée"""
        if obj.police_creee:
            return format_html(
                '<span style="color: green;">✅ Police {}</span>',
                obj.police_creee.numero_police
            )
        return format_html('<span style="color: gray;">➖ Pas de police</span>')
    a_une_police.short_description = "Police créée"
    
    # ========================================================================
    # ACTIONS ADMIN
    # ========================================================================
    
    def marquer_brouillon(self, request, queryset):
        """Marque les devis sélectionnés comme brouillon"""
        count = queryset.update(statut='brouillon')
        self.message_user(
            request, 
            f"✅ {count} devis marqué(s) comme BROUILLON.",
            level='success'
        )
    marquer_brouillon.short_description = "📝 Marquer comme BROUILLON"
    
    def marquer_envoye(self, request, queryset):
        """Marque les devis sélectionnés comme envoyés"""
        count = queryset.update(statut='envoye')
        self.message_user(
            request, 
            f"✅ {count} devis marqué(s) comme ENVOYÉ.",
            level='success'
        )
    marquer_envoye.short_description = "📧 Marquer comme ENVOYÉ"
    
    def marquer_accepte(self, request, queryset):
        """Marque les devis sélectionnés comme acceptés"""
        count = queryset.update(statut='accepte')
        self.message_user(
            request, 
            f"✅ {count} devis marqué(s) comme ACCEPTÉ. Vous pouvez maintenant les convertir en police.",
            level='success'
        )
    marquer_accepte.short_description = "✅ Marquer comme ACCEPTÉ"
    
    def marquer_refuse(self, request, queryset):
        """Marque les devis sélectionnés comme refusés"""
        count = queryset.update(statut='refuse')
        self.message_user(
            request, 
            f"❌ {count} devis marqué(s) comme REFUSÉ.",
            level='warning'
        )
    marquer_refuse.short_description = "❌ Marquer comme REFUSÉ"
    
    def generer_pdf(self, request, queryset):
        """Génère le PDF pour les devis sélectionnés"""
        count = 0
        for devis in queryset:
            try:
                pdf_generator = DevisPDFGenerator(devis)
                pdf_path = f'devis/devis_{devis.numero_devis}.pdf'
                full_path = os.path.join('media', pdf_path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                pdf_generator.generate(full_path)
                devis.fichier_pdf = pdf_path
                devis.save()
                count += 1
            except Exception as e:
                self.message_user(
                    request,
                    f"❌ Erreur lors de la génération du PDF pour {devis.numero_devis}: {str(e)}",
                    level='error'
                )
        
        if count > 0:
            self.message_user(
                request,
                f"✅ {count} PDF généré(s) avec succès!",
                level='success'
            )
    generer_pdf.short_description = "📄 Générer le PDF"
    
    def convertir_en_police(self, request, queryset):
        """Convertit les devis acceptés en polices d'assurance"""
        import uuid
        from django.utils import timezone
        
        count_success = 0
        count_errors = 0
        
        for devis in queryset:
            # Vérifications
            if devis.statut != 'accepte':
                self.message_user(
                    request,
                    f"⚠️ Le devis {devis.numero_devis} n'est pas accepté (statut: {devis.get_statut_display()})",
                    level='warning'
                )
                count_errors += 1
                continue
            
            if devis.police_creee:
                self.message_user(
                    request,
                    f"⚠️ Une police existe déjà pour le devis {devis.numero_devis} (Police: {devis.police_creee.numero_police})",
                    level='warning'
                )
                count_errors += 1
                continue
            
            # Créer la police
            try:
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
                
                count_success += 1
                
            except Exception as e:
                self.message_user(
                    request,
                    f"❌ Erreur lors de la création de la police pour {devis.numero_devis}: {str(e)}",
                    level='error'
                )
                count_errors += 1
        
        # Messages de résumé
        if count_success > 0:
            self.message_user(
                request,
                f"🎉 {count_success} police(s) créée(s) avec succès!",
                level='success'
            )
        
        if count_errors > 0:
            self.message_user(
                request,
                f"⚠️ {count_errors} devis non converti(s) (voir les messages ci-dessus)",
                level='warning'
            )
    
    convertir_en_police.short_description = "🎫 Convertir en POLICE D'ASSURANCE"