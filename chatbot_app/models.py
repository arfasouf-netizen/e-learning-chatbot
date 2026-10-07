from django.db import models

# Create your models here.
class Apprentissage(models.Model):
    question = models.TextField()
    reponse_correcte = models.TextField()
    reponse_originale = models.TextField(blank=True)
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    approuve = models.BooleanField(default=False)  # admin valide avant d'ajouter à la FAQ