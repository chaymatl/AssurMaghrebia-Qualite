# espace_client/pdf_generator.py
"""
Générateur de PDF professionnel pour les devis AssurMaghrebia
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from django.conf import settings
from datetime import datetime
import os


class DevisPDFGenerator:
    """Génère un PDF professionnel pour un devis d'assurance"""
    
    def __init__(self, devis):
        self.devis = devis
        self.width, self.height = A4
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Crée des styles personnalisés pour le PDF"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a5490'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1a5490'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='RightAlign',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT
        ))
    
    def generate(self, output_path):
        """Génère le PDF et le sauvegarde"""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # Construction du contenu
        story = []
        
        # En-tête
        story.extend(self._build_header())
        story.append(Spacer(1, 0.5*cm))
        
        # Informations client
        story.extend(self._build_client_info())
        story.append(Spacer(1, 0.5*cm))
        
        # Détails du devis
        story.extend(self._build_devis_details())
        story.append(Spacer(1, 0.5*cm))
        
        # Garanties
        story.extend(self._build_guarantees())
        story.append(Spacer(1, 0.5*cm))
        
        # Tableau des montants
        story.extend(self._build_pricing_table())
        story.append(Spacer(1, 0.5*cm))
        
        # Conditions générales
        story.extend(self._build_footer())
        
        # Génération du PDF
        doc.build(story, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
        
        return output_path
    
    def _build_header(self):
        """Construit l'en-tête du devis"""
        elements = []
        
        # Logo et titre (simulé)
        title = Paragraph(
            "<b>AssurMaghrebia</b><br/><font size=10>Votre partenaire assurance</font>",
            self.styles['CustomTitle']
        )
        elements.append(title)
        
        # Ligne de séparation
        elements.append(Spacer(1, 0.3*cm))
        
        # Informations du devis
        date_creation_str = self.devis.date_creation.strftime("%d/%m/%Y") if self.devis.date_creation else "N/A"
        date_validite_str = self.devis.date_validite.strftime("%d/%m/%Y") if self.devis.date_validite else "N/A"
        
        devis_info = [
            ['<b>DEVIS D\'ASSURANCE</b>', ''],
            [f'Numéro: {self.devis.numero_devis}', f'Date: {date_creation_str}'],
            [f'Valable jusqu\'au: {date_validite_str}', '']
        ]
        
        table = Table(devis_info, colWidths=[9*cm, 8*cm])
        table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 12),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        elements.append(table)
        
        return elements
    
    def _build_client_info(self):
        """Construit la section informations client"""
        elements = []
        
        elements.append(Paragraph('<b>INFORMATIONS CLIENT</b>', self.styles['CustomHeading']))
        
        client = self.devis.client
        user = client.user
        
        client_data = [
            ['Nom complet:', f'{user.first_name} {user.last_name}'],
            ['CIN:', client.cin],
            ['Email:', user.email],
            ['Téléphone:', client.telephone],
            ['Adresse:', client.adresse],
        ]
        
        table = Table(client_data, colWidths=[5*cm, 12*cm])
        table.setStyle(TableStyle([
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ]))
        elements.append(table)
        
        return elements
    
    def _build_devis_details(self):
        """Construit les détails du devis selon le type d'assurance"""
        elements = []
        
        elements.append(Paragraph('<b>DÉTAILS DE L\'ASSURANCE</b>', self.styles['CustomHeading']))
        
        details_data = [
            ['Type d\'assurance:', self.devis.get_type_assurance_display()],
        ]
        
        # Détails spécifiques selon le type
        if self.devis.type_assurance == 'auto' and self.devis.marque_vehicule:
            details_data.extend([
                ['Marque:', self.devis.marque_vehicule],
                ['Modèle:', self.devis.modele_vehicule or 'N/A'],
                ['Année:', str(self.devis.annee_vehicule) if self.devis.annee_vehicule else 'N/A'],
                ['Puissance fiscale:', f'{self.devis.puissance_fiscale} CV' if self.devis.puissance_fiscale else 'N/A'],
            ])
        
        elif self.devis.type_assurance == 'habitation' and self.devis.surface_habitation:
            details_data.extend([
                ['Surface:', f'{self.devis.surface_habitation} m²'],
                ['Valeur mobilier:', f'{self.devis.valeur_mobilier} TND' if self.devis.valeur_mobilier else 'N/A'],
            ])
        
        elif self.devis.type_assurance == 'sante':
            details_data.extend([
                ['Nombre de bénéficiaires:', str(self.devis.nombre_beneficiaires)],
                ['Âge assuré principal:', str(self.devis.age_assure_principal) if self.devis.age_assure_principal else 'N/A'],
            ])
        
        if self.devis.franchise > 0:
            details_data.append(['Franchise:', f'{self.devis.franchise} TND'])
        
        table = Table(details_data, colWidths=[5*cm, 12*cm])
        table.setStyle(TableStyle([
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ]))
        elements.append(table)
        
        return elements
    
    def _build_guarantees(self):
        """Construit la section garanties"""
        elements = []
        
        if self.devis.garanties:
            elements.append(Paragraph('<b>GARANTIES INCLUSES</b>', self.styles['CustomHeading']))
            
            garanties_text = self.devis.garanties.replace('\n', '<br/>')
            elements.append(Paragraph(garanties_text, self.styles['Normal']))
        
        return elements
    
    def _build_pricing_table(self):
        """Construit le tableau des tarifs"""
        elements = []
        
        elements.append(Paragraph('<b>TARIFICATION</b>', self.styles['CustomHeading']))
        
        prime_mensuelle = self.devis.prime_mensuelle if self.devis.prime_mensuelle is not None else 0
        prime_annuelle = self.devis.prime_annuelle if self.devis.prime_annuelle is not None else 0
        
        pricing_data = [
            ['<b>Désignation</b>', '<b>Montant</b>'],
            ['Prime mensuelle', f'{prime_mensuelle:.2f} TND'],
            ['Prime annuelle', f'{prime_annuelle:.2f} TND'],
        ]
        
        table = Table(pricing_data, colWidths=[12*cm, 5*cm])
        table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 11),
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e6f2ff')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
        ]))
        elements.append(table)
        
        return elements
    
    def _build_footer(self):
        """Construit le pied de page avec conditions"""
        elements = []
        
        elements.append(Spacer(1, 1*cm))
        
        conditions = """
        <b>CONDITIONS GÉNÉRALES:</b><br/>
        • Ce devis est valable 30 jours à compter de la date d'émission.<br/>
        • Les tarifs indiqués sont susceptibles de modification selon les informations fournies.<br/>
        • L'acceptation de ce devis engage les deux parties.<br/>
        • Pour plus d'informations, contactez-nous au +216 XX XXX XXX<br/>
        <br/>
        <i>AssurMaghrebia - Société d'assurance agréée - Tunis, Tunisie</i>
        """
        
        elements.append(Paragraph(conditions, self.styles['Normal']))
        
        if self.devis.observations:
            elements.append(Spacer(1, 0.5*cm))
            elements.append(Paragraph('<b>Observations:</b>', self.styles['CustomHeading']))
            elements.append(Paragraph(self.devis.observations, self.styles['Normal']))
        
        return elements
    
    def _add_page_number(self, canvas, doc):
        """Ajoute le numéro de page"""
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        canvas.drawRightString(self.width - 2*cm, 1*cm, text)
        canvas.restoreState()
