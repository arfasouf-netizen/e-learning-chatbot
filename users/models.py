from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    ROLES = [
        ('etudiant', 'Étudiant'),
        ('enseignant', 'Enseignant'),
        ('admin', 'Administrateur'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLES, default='etudiant')
    matricule = models.CharField(max_length=50, blank=True, null=True, unique=True)
    bio = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    niveau_etude = models.CharField(max_length=100, blank=True, null=True)
    abonnement_actif = models.BooleanField(default=False)
    abonnement_date = models.DateTimeField(blank=True, null=True)
    abonnement_fin = models.DateTimeField(blank=True, null=True)
    points = models.IntegerField(default=0)
    badges = models.CharField(max_length=255, blank=True, default='')
    push_subscription = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

class Abonnement(models.Model):
    TYPES = [
        ('gratuit', 'Gratuit'),
        ('mensuel', 'Mensuel'),
        ('annuel', 'Annuel'),
        ('semestriel', 'Semestriel'),
    ]
    
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPES, default='gratuit')
    prix = models.IntegerField(default=0, help_text="Prix en FCFA")
    duree_jours = models.IntegerField(default=30)
    description = models.TextField(blank=True)
    fonctionnalites = models.TextField(blank=True, help_text="Séparées par des virgules")
    
    def __str__(self):
        return f"{self.nom} - {self.prix} FCFA"

class Paiement(models.Model):
    STATUTS = [
        ('en_attente', 'En attente'),
        ('valide', 'Validé'),
        ('echoue', 'Échoué'),
        ('rembourse', 'Remboursé'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='paiements')
    abonnement = models.ForeignKey(Abonnement, on_delete=models.CASCADE)
    montant = models.IntegerField()
    reference = models.CharField(max_length=255, unique=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default='en_attente')
    date_paiement = models.DateTimeField(auto_now_add=True)
    date_expiration = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.abonnement.nom} - {self.statut}"

class TransactionMobileMoney(models.Model):
    STATUTS = [
        ('en_attente', 'En attente de confirmation'),
        ('confirme', 'Confirmé'),
        ('annule', 'Annulé'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    abonnement = models.ForeignKey(Abonnement, on_delete=models.CASCADE)
    montant = models.IntegerField()
    telephone = models.CharField(max_length=15, help_text="Numéro de téléphone (ex: 6X XX XX XX XX)")
    operateur = models.CharField(max_length=20, choices=[('mtn', 'MTN Mobile Money'), ('orange', 'Orange Money')])
    reference = models.CharField(max_length=255, unique=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default='en_attente')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_confirmation = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.abonnement.nom} - {self.montant} FCFA - {self.statut}"