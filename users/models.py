from django.db import models
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

# =====================================================================
# MODÈLE ABONNEMENT
# =====================================================================
class Abonnement(models.Model):
    TYPE_CHOICES = [
        ('gratuit', 'Gratuit'),
        ('premium', 'Premium'),
        ('pro', 'Pro'),
    ]

    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='gratuit')
    description = models.TextField(blank=True)
    fonctionnalites = models.TextField(blank=True, help_text="Liste des fonctionnalités incluses")
    prix = models.IntegerField(default=0)          # en FCFA
    duree_jours = models.IntegerField(default=30)

    def __str__(self):
        return f"{self.nom} - {self.prix} FCFA"


# =====================================================================
# MODÈLE PROFIL (avec gestion d'expiration)
# =====================================================================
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

    # Abonnement
    abonnement_actif = models.BooleanField(default=False)
    abonnement_date = models.DateTimeField(null=True, blank=True)
    abonnement_fin = models.DateTimeField(null=True, blank=True)

    # Gamification
    points = models.IntegerField(default=0)
    badges = models.TextField(blank=True, default='')
    niveau = models.IntegerField(default=1)
    xp_prochain_niveau = models.IntegerField(default=100)

    # Push notifications
    push_subscription = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

    def est_expire(self):
        """Vérifie si l'abonnement est expiré"""
        if not self.abonnement_actif:
            return True
        if self.abonnement_fin and self.abonnement_fin < timezone.now():
            return True
        return False

    def jours_restants(self):
        """Nombre de jours restants avant expiration"""
        if not self.abonnement_actif or not self.abonnement_fin:
            return 0
        delta = self.abonnement_fin - timezone.now()
        return max(0, delta.days)

    def activer_abonnement(self, abonnement):
        """Active un abonnement pour l'utilisateur"""
        self.abonnement_actif = True
        self.abonnement_date = timezone.now()
        self.abonnement_fin = timezone.now() + timedelta(days=abonnement.duree_jours)
        self.save()


# =====================================================================
# MODÈLE PAIEMENT (Stripe)
# =====================================================================
class Paiement(models.Model):
    STATUTS = [
        ('en_attente', 'En attente'),
        ('valide', 'Validé'),
        ('echoue', 'Échoué'),
        ('rembourse', 'Remboursé'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='paiements')
    abonnement = models.ForeignKey('Abonnement', on_delete=models.CASCADE)
    montant = models.IntegerField()
    reference = models.CharField(max_length=255, unique=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default='en_attente')
    date_paiement = models.DateTimeField(auto_now_add=True)
    date_expiration = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.abonnement.nom} - {self.statut}"


# =====================================================================
# MODÈLE TRANSACTION MOBILE MONEY
# =====================================================================
class TransactionMobileMoney(models.Model):
    STATUTS = [
        ('en_attente', 'En attente de confirmation'),
        ('confirme', 'Confirmé'),
        ('annule', 'Annulé'),
    ]

    OPERATEURS = [
        ('mtn', 'MTN Mobile Money'),
        ('orange', 'Orange Money'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    abonnement = models.ForeignKey('Abonnement', on_delete=models.CASCADE)
    montant = models.IntegerField()
    telephone = models.CharField(max_length=15, help_text="Numéro de téléphone (ex: +237 6X XX XX XX)")
    operateur = models.CharField(max_length=20, choices=OPERATEURS)
    reference = models.CharField(max_length=255, unique=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default='en_attente')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_confirmation = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.abonnement.nom} - {self.montant} FCFA - {self.statut}"


# =====================================================================
# SIGNAUX – Création automatique du Profile
# =====================================================================
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()