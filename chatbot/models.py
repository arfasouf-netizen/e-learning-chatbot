from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class FAQ(models.Model):
    """
    Questions/Réponses gérées via l'admin
    """
    question = models.CharField(max_length=500, unique=True)
    reponse = models.TextField()
    actif = models.BooleanField(default=True, help_text="Décocher pour désactiver sans supprimer")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    auteur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.question[:50]

    class Meta:
        ordering = ['question']
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"


class FeedbackChatbot(models.Model):
    """
    Suggestions d'amélioration des réponses (par les utilisateurs)
    """
    question = models.TextField()
    reponse_proposee = models.TextField()
    reponse_originale = models.TextField(blank=True)
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    approuve = models.BooleanField(default=False, help_text="Cocher pour intégrer à la FAQ")
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback de {self.utilisateur or 'Anonyme'} - {self.question[:30]}"

    class Meta:
        ordering = ['-date_creation']