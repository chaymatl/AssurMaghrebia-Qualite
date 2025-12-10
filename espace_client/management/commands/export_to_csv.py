from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from espace_client.models import ClientMaghrebia, PoliceMaghrebia
from espace_client.devis_models import Devis
from sinistre.models import Sinistre
import csv
import os

class Command(BaseCommand):
    help = 'Export all tables to CSV for Power BI'

    def handle(self, *args, **kwargs):
        output_dir = r'C:\Users\lenovo\Desktop\PowerBI_Data'
        
        # Create directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            self.stdout.write(f'Created directory: {output_dir}')
        
        self.stdout.write('📊 Exporting data to CSV...')
        
        # 1. Export Users
        self.export_users(output_dir)
        
        # 2. Export Clients
        self.export_clients(output_dir)
        
        # 3. Export Polices
        self.export_polices(output_dir)
        
        # 4. Export Devis
        self.export_devis(output_dir)
        
        # 5. Export Sinistres
        self.export_sinistres(output_dir)
        
        self.stdout.write(self.style.SUCCESS(f'✅ All data exported to: {output_dir}'))
        self.stdout.write(self.style.SUCCESS('You can now import these CSV files into Power BI!'))
    
    def export_users(self, output_dir):
        filepath = os.path.join(output_dir, 'auth_user.csv')
        users = User.objects.all()
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'username', 'email', 'first_name', 'last_name', 
                           'is_staff', 'is_active', 'date_joined', 'last_login'])
            
            for user in users:
                writer.writerow([
                    user.id,
                    user.username,
                    user.email or '',
                    user.first_name or '',
                    user.last_name or '',
                    user.is_staff,
                    user.is_active,
                    user.date_joined.strftime('%Y-%m-%d %H:%M:%S') if user.date_joined else '',
                    user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else ''
                ])
        
        self.stdout.write(f'  ✓ Exported {users.count()} users')
    
    def export_clients(self, output_dir):
        filepath = os.path.join(output_dir, 'espace_client_clientmaghrebia.csv')
        clients = ClientMaghrebia.objects.all()
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'user_id', 'cin', 'telephone', 'adresse', 'date_inscription'])
            
            for client in clients:
                writer.writerow([
                    client.id,
                    client.user_id,
                    client.cin or '',
                    client.telephone or '',
                    client.adresse or '',
                    client.date_inscription.strftime('%Y-%m-%d') if client.date_inscription else ''
                ])
        
        self.stdout.write(f'  ✓ Exported {clients.count()} clients')
    
    def export_polices(self, output_dir):
        filepath = os.path.join(output_dir, 'espace_client_policemaghrebia.csv')
        polices = PoliceMaghrebia.objects.all()
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'client_id', 'numero_police', 'type_assurance', 
                           'date_effet', 'date_expiration', 'prime_mensuelle', 'est_active'])
            
            for police in polices:
                writer.writerow([
                    police.id,
                    police.client_id,
                    police.numero_police or '',
                    police.type_assurance or '',
                    police.date_effet.strftime('%Y-%m-%d') if police.date_effet else '',
                    police.date_expiration.strftime('%Y-%m-%d') if police.date_expiration else '',
                    str(police.prime_mensuelle) if police.prime_mensuelle else '0',
                    police.est_active
                ])
        
        self.stdout.write(f'  ✓ Exported {polices.count()} polices')
    
    def export_devis(self, output_dir):
        filepath = os.path.join(output_dir, 'espace_client_devis.csv')
        devis_list = Devis.objects.all()
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'client_id', 'numero_devis', 'type_assurance', 
                           'marque_vehicule', 'modele_vehicule', 'annee_vehicule', 'puissance_fiscale',
                           'surface_habitation', 'valeur_mobilier', 'nombre_beneficiaires', 'age_assure_principal',
                           'prime_mensuelle', 'prime_annuelle', 'franchise', 'statut', 
                           'date_creation', 'date_validite'])
            
            for devis in devis_list:
                writer.writerow([
                    devis.id,
                    devis.client_id,
                    devis.numero_devis or '',
                    devis.type_assurance or '',
                    devis.marque_vehicule or '',
                    devis.modele_vehicule or '',
                    devis.annee_vehicule or 0,
                    devis.puissance_fiscale or 0,
                    devis.surface_habitation or 0,
                    str(devis.valeur_mobilier) if devis.valeur_mobilier else '0',
                    devis.nombre_beneficiaires or 0,
                    devis.age_assure_principal or 0,
                    str(devis.prime_mensuelle) if devis.prime_mensuelle else '0',
                    str(devis.prime_annuelle) if devis.prime_annuelle else '0',
                    str(devis.franchise) if devis.franchise else '0',
                    devis.statut or '',
                    devis.date_creation.strftime('%Y-%m-%d %H:%M:%S') if devis.date_creation else '',
                    devis.date_validite.strftime('%Y-%m-%d') if devis.date_validite else ''
                ])
        
        self.stdout.write(f'  ✓ Exported {devis_list.count()} devis')
    
    def export_sinistres(self, output_dir):
        filepath = os.path.join(output_dir, 'sinistre_sinistre.csv')
        sinistres = Sinistre.objects.all()
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'client_id', 'titre', 'type_sinistre', 'description', 
                           'statut', 'montant_demande', 'date_declaration'])
            
            for sinistre in sinistres:
                writer.writerow([
                    sinistre.id,
                    sinistre.client_id,
                    sinistre.titre or '',
                    sinistre.type_sinistre or '',
                    sinistre.description or '',
                    sinistre.statut or '',
                    str(sinistre.montant_demande) if sinistre.montant_demande else '0',
                    sinistre.date_declaration.strftime('%Y-%m-%d %H:%M:%S') if sinistre.date_declaration else ''
                ])
        
        self.stdout.write(f'  ✓ Exported {sinistres.count()} sinistres')
