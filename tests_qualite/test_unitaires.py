
import os
import sys
import django
from django.test import TestCase
from django.utils import timezone
from decimal import Decimal

# CORRECTION : Ajouter le dossier racine du projet au chemin Python
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configuration de l'environnement Django pour les tests
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "assurmaghrebia.settings")
django.setup()

from django.contrib.auth.models import User
from espace_client.models import ClientMaghrebia
from espace_client.devis_models import Devis

class TestCalculDevis(TestCase):
    """
    Scénario de Test Unitaire :
    Nous vérifions ici la logique métier de calcul des primes et la génération
    automatique des numéros de devis, sans passer par l'interface graphique.
    C'est un test 'Boîte Blanche'.
    """

    def setUp(self):
        """Préparation des données de test (cette méthode s'exécute avant chaque test)"""
        # 1. Création d'un utilisateur et client factice
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client = ClientMaghrebia.objects.create(
            user=self.user,
            cin='12345678',
            telephone='22333444',
            adresse='10 Rue Test'
        )

    def test_creation_devis_auto(self):
        """Test de la création d'un devis Auto et vérification des calculs"""
        print("\n--- Exécution du Test Unitaire : Création Devis Auto ---")
        
        # 2. Création d'un devis
        devis = Devis.objects.create(
            client=self.client,
            type_assurance='auto',
            marque_vehicule='Peugeot',
            modele_vehicule='208',
            prime_mensuelle=Decimal('100.00') # On simule une prime mensuelle de 100 DT
        )

        # 3. Vérifications (Assertions)
        
        # Vérifier que le numéro de devis a été généré automatiquement
        print(f"Numéro de devis généré : {devis.numero_devis}")
        self.assertTrue(devis.numero_devis.startswith('DV-'), "Le numéro de devis doit commencer par DV-")
        
        # Vérifier le calcul de la prime annuelle (Règle métier : mensuelle * 12)
        expected_annuelle = Decimal('1200.00')
        print(f"Prime Mensuelle: {devis.prime_mensuelle} -> Prime Annuelle Calculée: {devis.prime_annuelle}")
        self.assertEqual(devis.prime_annuelle, expected_annuelle, "La prime annuelle doit être exactement 12x la mensuelle")

        # Vérifier la date de validité (Règle métier : +30 jours)
        delta_days = (devis.date_validite - timezone.now().date()).days
        # On accepte 29 ou 30 jours selon l'heure exacte
        self.assertIn(delta_days, [29, 30], "La validité doit être de 30 jours")
        
        print(">>> TEST SUCCÈS : La logique métier du Devis est valide.")

    def test_validite_devis(self):
        """Test de la propriété est_valide"""
        devis = Devis.objects.create(
            client=self.client,
            type_assurance='voyage',
            prime_mensuelle=50
        )
        self.assertTrue(devis.est_valide, "Un devis nouvellement créé doit être valide")
        
        # Simulation d'un refus
        devis.statut = 'refuse'
        devis.save()
        self.assertFalse(devis.est_valide, "Un devis refusé ne doit plus être valide")

if __name__ == "__main__":
    import unittest
    unittest.main()
