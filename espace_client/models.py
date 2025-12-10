"""
Modèles de données pour l'espace client AssurMaghrebia

Ce fichier définit les modèles principaux :
- ClientMaghrebia : Informations des clients
- PoliceMaghrebia : Polices d'assurance actives
"""

from django.db import models
from django.contrib.auth.models import User



class ClientMaghrebia(models.Model):
    """
    Modèle représentant un client de l'assurance.
    
    Chaque client est lié à un utilisateur Django (User) et contient
    ses informations personnelles (CIN, téléphone, adresse).
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cin = models.CharField(max_length=8, unique=True, verbose_name="CIN")
    telephone = models.CharField(max_length=12)
    adresse = models.TextField()
    date_inscription = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"


class PoliceMaghrebia(models.Model):
    """
    Modèle représentant une police d'assurance.
    
    Une police est créée après l'acceptation d'un devis par le client.
    Elle contient les informations du contrat d'assurance.
    """
    TYPE_CHOICES = [
        ('auto', 'Assurance Auto (RC + Tous Risques)'),
        ('sante', 'Assurance Santé (Médiplus, etc.)'),
        ('habitation', 'Assurance Habitation'),
        ('voyage', 'Assurance Voyage'),
    ]
    client = models.ForeignKey(ClientMaghrebia, on_delete=models.CASCADE)
    numero_police = models.CharField(max_length=20, unique=True)  # ex: MA-2025-12345
    type_assurance = models.CharField(max_length=20, choices=TYPE_CHOICES)
    date_effet = models.DateField()
    date_expiration = models.DateField()
    prime_mensuelle = models.DecimalField(max_digits=10, decimal_places=2)
    est_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.numero_police} - {self.get_type_assurance_display()}"


# Import du modèle Devis (pour éviter les imports circulaires)
from .devis_models import Devis