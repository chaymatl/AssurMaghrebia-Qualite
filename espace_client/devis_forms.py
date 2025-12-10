# espace_client/devis_forms.py
from django import forms
from .devis_models import Devis
from .models import ClientMaghrebia


class DevisForm(forms.ModelForm):
    """Formulaire pour créer un devis d'assurance"""
    
    class Meta:
        model = Devis
        fields = [
            'client',
            'type_assurance',
            'marque_vehicule',
            'modele_vehicule',
            'annee_vehicule',
            'puissance_fiscale',
            'surface_habitation',
            'valeur_mobilier',
            'nombre_beneficiaires',
            'age_assure_principal',
            'prime_mensuelle',
            'franchise',
            'garanties',
            'observations',
        ]
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'type_assurance': forms.Select(attrs={'class': 'form-control'}),
            'marque_vehicule': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Peugeot'}),
            'modele_vehicule': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 208'}),
            'annee_vehicule': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2023'}),
            'puissance_fiscale': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '6'}),
            'surface_habitation': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '120'}),
            'valeur_mobilier': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'nombre_beneficiaires': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'age_assure_principal': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '35'}),
            'prime_mensuelle': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'franchise': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'garanties': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Liste des garanties incluses:\n- Responsabilité civile\n- Dommages tous accidents\n- Vol et incendie\n...'
            }),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Rendre certains champs optionnels selon le contexte
        self.fields['marque_vehicule'].required = False
        self.fields['modele_vehicule'].required = False
        self.fields['annee_vehicule'].required = False
        self.fields['puissance_fiscale'].required = False
        self.fields['surface_habitation'].required = False
        self.fields['valeur_mobilier'].required = False
        self.fields['age_assure_principal'].required = False
        self.fields['observations'].required = False
        self.fields['garanties'].required = False
    
    def clean(self):
        cleaned_data = super().clean()
        type_assurance = cleaned_data.get('type_assurance')
        
        # Validation conditionnelle selon le type d'assurance
        if type_assurance == 'auto':
            if not cleaned_data.get('marque_vehicule'):
                raise forms.ValidationError("La marque du véhicule est requise pour une assurance auto.")
        
        elif type_assurance == 'habitation':
            if not cleaned_data.get('surface_habitation'):
                raise forms.ValidationError("La surface de l'habitation est requise.")
        
        return cleaned_data


class DevisClientForm(forms.ModelForm):
    """Formulaire simplifié pour qu'un client demande un devis"""
    
    class Meta:
        model = Devis
        fields = [
            'type_assurance',
            'marque_vehicule',
            'modele_vehicule',
            'annee_vehicule',
            'puissance_fiscale',
            'surface_habitation',
            'valeur_mobilier',
            'nombre_beneficiaires',
            'age_assure_principal',
            'observations',
        ]
        widgets = {
            'type_assurance': forms.Select(attrs={'class': 'form-control'}),
            'marque_vehicule': forms.TextInput(attrs={'class': 'form-control'}),
            'modele_vehicule': forms.TextInput(attrs={'class': 'form-control'}),
            'annee_vehicule': forms.NumberInput(attrs={'class': 'form-control'}),
            'puissance_fiscale': forms.NumberInput(attrs={'class': 'form-control'}),
            'surface_habitation': forms.NumberInput(attrs={'class': 'form-control'}),
            'valeur_mobilier': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'nombre_beneficiaires': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'age_assure_principal': forms.NumberInput(attrs={'class': 'form-control'}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
