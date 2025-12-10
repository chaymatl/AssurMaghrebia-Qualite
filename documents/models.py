# documents/models.py
from django.db import models
from django.core.validators import FileExtensionValidator
from espace_client.models import ClientMaghrebia, PoliceMaghrebia
from sinistre.models import Sinistre
from django.utils import timezone
import os


def validate_file_size(file):
    """Valide que le fichier ne dépasse pas 10 MB"""
    max_size_mb = 10
    if file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f'La taille du fichier ne doit pas dépasser {max_size_mb} MB')


class DocumentMaghrebia(models.Model):
    """Documents uploadés par les clients (justificatifs, pièces jointes)"""
    
    TYPE_CHOICES = [
        ('sinistre', 'Document sinistre'),
        ('police', 'Document police'),
        ('permis', 'Permis de conduire'),
        ('carte_grise', 'Carte grise'),
        ('cin', 'CIN'),
        ('facture', 'Facture'),
        ('photo', 'Photo/Image'),
        ('constat', 'Constat amiable'),
        ('certificat', 'Certificat médical'),
        ('devis_reparation', 'Devis de réparation'),
        ('autre', 'Autre'),
    ]
    
    # Relations
    client = models.ForeignKey(
        ClientMaghrebia,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    
    sinistre = models.ForeignKey(
        Sinistre,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='documents',
        verbose_name="Sinistre associé"
    )
    
    police = models.ForeignKey(
        PoliceMaghrebia,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='documents',
        verbose_name="Police associée"
    )
    
    # Informations document
    type_document = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name="Type de document"
    )
    
    titre = models.CharField(
        max_length=200,
        verbose_name="Titre",
        help_text="Nom descriptif du document"
    )
    
    fichier = models.FileField(
        upload_to='documents/%Y/%m/',
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx']
            ),
            validate_file_size
        ],
        verbose_name="Fichier"
    )
    
    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )
    
    # Métadonnées
    date_upload = models.DateTimeField(
        default=timezone.now,
        verbose_name="Date d'upload"
    )
    
    taille_fichier = models.IntegerField(
        editable=False,
        help_text="Taille en bytes",
        null=True
    )
    
    est_verifie = models.BooleanField(
        default=False,
        verbose_name="Vérifié par l'admin"
    )
    
    date_verification = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de vérification"
    )
    
    class Meta:
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ['-date_upload']
    
    def save(self, *args, **kwargs):
        if self.fichier:
            self.taille_fichier = self.fichier.size
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.titre} - {self.get_type_document_display()}"
    
    @property
    def taille_formatee(self):
        """Retourne la taille du fichier formatée"""
        if not self.taille_fichier:
            return "0 KB"
        
        size_kb = self.taille_fichier / 1024
        if size_kb < 1024:
            return f"{size_kb:.1f} KB"
        else:
            size_mb = size_kb / 1024
            return f"{size_mb:.1f} MB"
    
    @property
    def extension(self):
        """Retourne l'extension du fichier"""
        return os.path.splitext(self.fichier.name)[1].lower()
    
    @property
    def est_image(self):
        """Vérifie si le document est une image"""
        return self.extension in ['.jpg', '.jpeg', '.png', '.gif']
    
    @property
    def est_pdf(self):
        """Vérifie si le document est un PDF"""
        return self.extension == '.pdf'


from django.core.exceptions import ValidationError
