
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

def create_presentation():
    # Configuration du document (Format Paysage pour faire "Présentation")
    filename = "tests_qualite/Presentation_Projet_Test.pdf"
    doc = SimpleDocTemplate(filename, pagesize=landscape(A4), rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    
    styles = getSampleStyleSheet()
    story = []

    # Styles personnalisés
    title_style = ParagraphStyle(
        'TitleCustom',
        parent=styles['Title'],
        fontSize=28,
        textColor=colors.HexColor('#1a5490'), # Bleu AssurMaghrebia
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    header_style = ParagraphStyle(
        'HeaderCustom',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1a5490'),
        spaceAfter=20,
        spaceBefore=10
    )
    
    normal_style = ParagraphStyle(
        'NormalCustom',
        parent=styles['Normal'],
        fontSize=14,
        leading=18,
        spaceAfter=10
    )
    
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontSize=14,
        leading=18,
        leftIndent=20,
        spaceAfter=5,
        bulletIndent=10
    )

    result_style = ParagraphStyle(
        'ResultCustom',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.whitesmoke,
        backColor=colors.HexColor('#28a745'), # Vert succès
        borderPadding=5,
        alignment=TA_CENTER
    )

    # --- SLIDE 1 : TITRE ---
    story.append(Spacer(1, 1.5*inch))
    story.append(Paragraph("PROJET DE TEST ET QUALITÉ LOGICIELLE", title_style))
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph("<b>Application Cible :</b> AssurMaghrebia", ParagraphStyle('Sub', parent=normal_style, alignment=TA_CENTER, fontSize=18)))
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("<b>Classe :</b> GLSI", ParagraphStyle('Sub2', parent=normal_style, alignment=TA_CENTER, fontSize=16)))
    story.append(PageBreak())

    # --- SLIDE 2 : OBJECTIFS ---
    story.append(Paragraph("1. Objectifs du Projet", header_style))
    story.append(Spacer(1, 0.2*inch))
    objectifs = [
        "• Vérifier la conformité fonctionnelle de l'application (Devis, Gestion).",
        "• Garantir la fiabilité des calculs métiers (Primes d'assurance).",
        "• Évaluer la performance (Tenue à la charge).",
        "• Auditer la sécurité (Protection contre les attaques Web).",
        "• Assurer la qualité du code (Normes PEP8)."
    ]
    for obj in objectifs:
        story.append(Paragraph(obj, bullet_style))
    story.append(PageBreak())

    # --- SLIDE 3 : STRATÉGIE ET OUTILS ---
    story.append(Paragraph("2. Stratégie & Outils Sélectionnés", header_style))
    story.append(Spacer(1, 0.2*inch))
    
    data = [
        ['Domaine', 'Outil Choisi', 'Rôle'],
        ['Tests Fonctionnels (UI)', 'Selenium', 'Automatisation Parcours Client'],
        ['Tests Unitaires', 'Unittest', 'Validation Logique Backend'],
        ['Performance', 'Script Charge (Python)', 'Simulation 100 requêtes //'],
        ['API', 'Postman', 'Validation des Endpoints'],
        ['Sécurité', 'Pentest & Django Check', 'XSS, CSRF, SSL'],
        ['Qualité Code', 'Pylint', 'Audit Statique']
    ]
    
    t = Table(data, colWidths=[200, 150, 250])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 12),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(PageBreak())

    # --- SLIDE 4 : RÉSULTATS FONCTIONNELS ---
    story.append(Paragraph("3. Résultats : Tests Fonctionnels (Selenium)", header_style))
    story.append(Paragraph("Scénario : Demande de Devis Auto Complète", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    steps = [
        "1. Connexion Utilisateur (Login sécurisé).",
        "2. Navigation vers le formulaire de devis.",
        "3. Remplissage automatique (Marque, Modèle, Puissance...).",
        "4. Soumission et Validation.",
        "5. Vérification de la présence dans la liste."
    ]
    for step in steps:
        story.append(Paragraph(step, bullet_style))
    
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph("✅ SUCCÈS TOTAL - Test Automatisé Validé", result_style))
    story.append(PageBreak())

    # --- SLIDE 5 : PERFORMANCE & SÉCURITÉ ---
    story.append(Paragraph("4. Performance & Sécurité", header_style))
    
    # Perf
    story.append(Paragraph("<b>Performance (Test de Charge) :</b>", normal_style))
    story.append(Paragraph("• Simulation : 50 utilisateurs simultanés.", bullet_style))
    story.append(Paragraph("• Temps moyen de réponse : <b>0.014 secondes</b>.", bullet_style))
    story.append(Paragraph("• Taux d'erreur : 0%.", bullet_style))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Sécu
    story.append(Paragraph("<b>Sécurité & API :</b>", normal_style))
    story.append(Paragraph("• Postman : Tous les endpoints répondent (200 OK).", bullet_style))
    story.append(Paragraph("• Protection CSRF : Active (Bloquage 403 confirmé).", bullet_style))
    story.append(Paragraph("• Protection XSS : Injections neutralisées.", bullet_style))
    
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph("✅ APPLICATION ROBUSTE ET PERFORMANTE", result_style))
    story.append(PageBreak())

    # --- SLIDE 6 : CONCLUSION ---
    story.append(Spacer(1, 1.5*inch))
    story.append(Paragraph("CONCLUSION", title_style))
    story.append(Paragraph("Le projet a permis de mettre en place une stratégie de test complète (Full Stack Testing).", normal_style))
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("L'application AssurMaghrebia est validée pour la mise en production.", 
                         ParagraphStyle('Conclu', parent=normal_style, fontSize=16, alignment=TA_CENTER, textColor=colors.HexColor('#1a5490'))))

    doc.build(story)
    print(f"Présentation générée : {filename}")

if __name__ == "__main__":
    create_presentation()
