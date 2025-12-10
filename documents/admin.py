# documents/admin.py
from django.contrib import admin
from .models import DocumentMaghrebia


@admin.register(DocumentMaghrebia)
class DocumentMaghrebiaAdmin(admin.ModelAdmin):
    list_display = [
        'titre',
        'type_document',
        'client',
        'taille_formatee',
        'date_upload',
        'est_verifie'
    ]
    list_filter = [
        'type_document',
        'est_verifie',
        'date_upload'
    ]
    search_fields = [
        'titre',
        'description',
        'client__user__email',
        'client__user__first_name',
        'client__user__last_name'
    ]
    readonly_fields = [
        'taille_fichier',
        'date_upload',
        'date_verification'
    ]
    list_per_page = 20
    date_hierarchy = 'date_upload'
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('client', 'type_document', 'titre', 'fichier')
        }),
        ('Associations', {
            'fields': ('sinistre', 'police'),
            'classes': ('collapse',)
        }),
        ('Détails', {
            'fields': ('description', 'taille_fichier')
        }),
        ('Vérification', {
            'fields': ('est_verifie', 'date_verification'),
            'classes': ('collapse',)
        }),
    )
    
    def taille_formatee(self, obj):
        return obj.taille_formatee
    taille_formatee.short_description = "Taille"
