# espace_client/devis_models.py
from django.db import models
from django.utils import timezone
from .models import ClientMaghrebia, PoliceMaghrebia
import uuid


class Devis(models.Model):
    """Modèle pour la génération de devis d'assurance"""
    
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('envoye', 'Envoyé'),
        ('accepte', 'Accepté'),
        ('refuse', 'Refusé'),
        ('expire', 'Expiré'),
    ]
    
    # Référence unique
    numero_devis = models.CharField(max_length=20, unique=True, editable=False)
    
    # Relations
    client = models.ForeignKey(
        ClientMaghrebia,
        on_delete=models.CASCADE,
        related_name='devis'
    )
    
    # Informations assurance
    type_assurance = models.CharField(
        max_length=20,
        choices=PoliceMaghrebia.TYPE_CHOICES,
        verbose_name="Type d'assurance"
    )
    
    # Détails véhicule (si assurance auto)
    marque_vehicule = models.CharField(max_length=50, blank=True, null=True)
    modele_vehicule = models.CharField(max_length=50, blank=True, null=True)
    annee_vehicule = models.IntegerField(blank=True, null=True)
    puissance_fiscale = models.IntegerField(blank=True, null=True, verbose_name="Puissance fiscale (CV)")
    
    # Détails habitation (si assurance habitation)
    surface_habitation = models.IntegerField(blank=True, null=True, verbose_name="Surface (m²)")
    valeur_mobilier = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Valeur du mobilier (TND)"
    )
    
    # Détails santé
    nombre_beneficiaires = models.IntegerField(default=1, verbose_name="Nombre de bénéficiaires")
    age_assure_principal = models.IntegerField(blank=True, null=True)
    
    # Montants
    prime_mensuelle = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Prime mensuelle (TND)"
    )
    prime_annuelle = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Prime annuelle (TND)"
    )
    
    # Franchises et garanties
    franchise = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Franchise (TND)"
    )
    garanties = models.TextField(
        blank=True,
        verbose_name="Garanties incluses"
    )
    
    # Dates
    date_creation = models.DateTimeField(default=timezone.now)
    date_validite = models.DateField(
        verbose_name="Valide jusqu'au",
        help_text="Le devis est valable 30 jours"
    )
    
    # Statut
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='brouillon'
    )
    
    # Notes
    observations = models.TextField(blank=True)
    
    # Fichier PDF généré
    fichier_pdf = models.FileField(
        upload_to='devis/',
        blank=True,
        null=True,
        verbose_name="Fichier PDF"
    )
    
    # Police créée à partir de ce devis
    police_creee = models.ForeignKey(
        'PoliceMaghrebia',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='devis_origine',
        verbose_name="Police créée"
    )
    
    class Meta:
        verbose_name = "Devis"
        verbose_name_plural = "Devis"
        ordering = ['-date_creation']
    
    def save(self, *args, **kwargs):
        if not self.numero_devis:
            # Génération automatique du numéro de devis
            now = timezone.now()
            self.numero_devis = f"DV-{now.year}-{str(uuid.uuid4().hex[:6]).upper()}"
        
        if not self.date_validite:
            # Validité de 30 jours par défaut
            self.date_validite = timezone.now().date() + timezone.timedelta(days=30)
        
        # Calcul prime annuelle
        if self.prime_mensuelle:
            self.prime_annuelle = self.prime_mensuelle * 12
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.numero_devis} - {self.client} - {self.get_type_assurance_display()}"
    
    @property
    def est_valide(self):
        """Vérifie si le devis est encore valide"""
        return timezone.now().date() <= self.date_validite and self.statut not in ['expire', 'accepte', 'refuse']
    
    @property
    def jours_restants(self):
        """Nombre de jours avant expiration"""
        if self.est_valide:
            delta = self.date_validite - timezone.now().date()
            return delta.days
        return 0
