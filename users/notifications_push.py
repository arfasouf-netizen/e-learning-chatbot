import json
from pywebpush import webpush
from django.conf import settings

def envoyer_notification_push(subscription_info, message, titre="📢 E-Learning"):
    """Envoyer une notification push à un utilisateur"""
    try:
        webpush(
            subscription_info=subscription_info,
            data=json.dumps({
                'title': titre,
                'body': message,
                'icon': '/static/icon-192.png',
                'badge': '/static/icon-72.png',
                'vibrate': [200, 100, 200]
            }),
            vapid_private_key=settings.VAPID_PRIVATE_KEY,
            vapid_claims={
                'sub': 'mailto:admin@elearning.com'
            }
        )
        return True
    except Exception as e:
        print(f"❌ Erreur push : {e}")
        return False