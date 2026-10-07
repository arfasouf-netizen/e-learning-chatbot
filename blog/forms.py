from django import forms
from .models import Commentaire

class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ['pseudo', 'contenu']
        widgets = {
            'contenu': forms.Textarea(attrs={
                'rows': 5,
                'class': 'form-control',
                'placeholder': 'Votre commentaire...'
            }),
            'pseudo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Votre pseudo (si non connecté)'
            }),
        }
        labels = {
            'pseudo': 'Pseudo',
            'contenu': 'Commentaire',
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user and self.user.is_authenticated:
            self.fields['pseudo'].widget = forms.HiddenInput()
            self.fields['pseudo'].required = False