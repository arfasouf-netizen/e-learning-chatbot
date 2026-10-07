from django import forms
from .models import Document

class DocumentImportForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['titre', 'description', 'fichier', 'cours']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'fichier': forms.FileInput(attrs={'class': 'form-control'}),
            'cours': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'titre': 'Titre du document',
            'description': 'Description (optionnelle)',
            'fichier': 'Fichier (PDF, DOCX, TXT)',
            'cours': 'Cours associé (optionnel)',
        }
        