from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Article
from notifications.models import Notification
from django.contrib.auth import get_user_model

User = get_user_model()

@receiver(post_save, sender=Article)
def notifier_nouvel_article(sender, instance, created, **kwargs):
    if created and instance.statut == 'publie':
        # Envoyer une notification à tous les utilisateurs actifs
        users = User.objects.filter(is_active=True)
        message = f"📝 Nouvel article : {instance.titre}"
        for user in users:
            Notification.objects.create(
                user=user,
                message=message,
                type='article',
                lien=instance.get_absolute_url()
            )