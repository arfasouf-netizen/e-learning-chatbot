from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class ConnexionLog(models.Model):
    """Journal des connexions des utilisateurs"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    page_visited = models.CharField(max_length=255, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.user.username if self.user else 'Anonyme'} - {self.date.strftime('%d/%m/%Y %H:%M')}"

        from django.db import models
from django.contrib.auth.models import User

class LoginAttempt(models.Model):
    """Suivi des tentatives de connexion échouées"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    successful = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.username} - {self.ip_address} - {'✅' if self.successful else '❌'}"