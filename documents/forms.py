# documents/forms.py
from django import forms
from .models import DocumentMaghrebia


class DocumentUploadForm(forms.ModelForm):
    """Formulaire pour l'upload de documents"""
    
    class Meta:
        model = DocumentMaghrebia
        fields = [
            'type_document',
            'titre',
            'fichier',
            'description',
            'sinistre',
            'police',
        ]
        widgets = {
            'type_document': forms.Select(attrs={'class': 'form-control'}),
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Permis de conduire recto-verso'
            }),
            'fichier': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description optionnelle du document'
            }),
            'sinistre': forms.Select(attrs={'class': 'form-control'}),
            'police': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Rendre certains champs optionnels
        self.fields['description'].required = False
        self.fields['sinistre'].required = False
        self.fields['police'].required = False
        
        # Filtrer les sinistres et polices selon l'utilisateur
        if user:
            from espace_client.models import ClientMaghrebia, PoliceMaghrebia
            from sinistre.models import Sinistre
            
            try:
                client = ClientMaghrebia.objects.get(user=user)
                self.fields['sinistre'].queryset = Sinistre.objects.filter(client=user)
                self.fields['police'].queryset = PoliceMaghrebia.objects.filter(client=client)
            except ClientMaghrebia.DoesNotExist:
                self.fields['sinistre'].queryset = Sinistre.objects.none()
                self.fields['police'].queryset = PoliceMaghrebia.objects.none()


class MultipleFileInput(forms.ClearableFileInput):
    """Widget pour upload multiple de fichiers"""
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """Champ pour gérer plusieurs fichiers"""
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result


class MultipleDocumentUploadForm(forms.Form):
    """Formulaire pour upload multiple de documents"""
    
    type_document = forms.ChoiceField(
        choices=DocumentMaghrebia.TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    fichiers = MultipleFileField(
        widget=MultipleFileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx',
            'multiple': True
        }),
        required=True
    )
    
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Description (optionnel)'
        })
    )
    
    sinistre = forms.IntegerField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    police = forms.IntegerField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
