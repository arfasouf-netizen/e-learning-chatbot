from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Mot de passe',
        validators=[validate_password]
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Confirmer le mot de passe'
    )
    
    role = forms.ChoiceField(
        choices=[('etudiant', '👨‍🎓 Étudiant'), ('enseignant', '👨‍🏫 Enseignant')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Rôle'
    )
    
    matricule = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Matricule',
        help_text='Ex: MAT-2026-001 (unique)'
    )
    
    phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Numéro de téléphone',
        help_text='Ex: 6X XX XX XX XX'
    )
    
    niveau_etude = forms.ChoiceField(
        choices=[
            ('', '-- Sélectionnez --'),
            ('aucun', 'Aucun'),
            ('bac', 'Baccalauréat'),
            ('licence1', 'Licence 1'),
            ('licence2', 'Licence 2'),
            ('licence3', 'Licence 3'),
            ('master1', 'Master 1'),
            ('master2', 'Master 2'),
            ('doctorat', 'Doctorat'),
            ('autre', 'Autre'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Niveau d\'étude'
    )
    
    code_enseignant = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Code enseignant (si vous êtes enseignant)',
        help_text='Laissez vide si vous êtes étudiant'
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        code = cleaned_data.get('code_enseignant')
        
        if role == 'enseignant':
            if not code or code != 'ENSEIGNANT2026':
                raise forms.ValidationError("❌ Code incorrect. Veuillez contacter l'administration pour obtenir le code enseignant.")
        
        return cleaned_data
    
    def clean_password_confirm(self):
        password = self.cleaned_data.get('password')
        password_confirm = self.cleaned_data.get('password_confirm')
        if password != password_confirm:
            raise forms.ValidationError('Les mots de passe ne correspondent pas.')
        return password_confirm
    
    def clean_matricule(self):
        matricule = self.cleaned_data.get('matricule')
        from users.models import Profile
        if Profile.objects.filter(matricule=matricule).exists():
            raise forms.ValidationError('Ce matricule est déjà utilisé.')
        return matricule