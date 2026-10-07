from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Notification(models.Model):
    TYPES = (
        ('info', 'Information'),
        ('succes', 'Succès'),
        ('alerte', 'Alerte'),
        ('article', 'Nouvel article'),
        ('rappel', 'Rappel'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    type = models.CharField(max_length=10, choices=TYPES, default='info')
    lien = models.CharField(max_length=255, blank=True, null=True, help_text="URL vers laquelle rediriger l'utilisateur")
    lu = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.user.username} - {self.message[:30]}"

    def marquer_lu(self):
        self.lu = True
        self.save()