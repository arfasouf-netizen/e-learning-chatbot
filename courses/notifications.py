from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from django.template.loader import render_to_string

def envoyer_email_certificat(user, cours):
    """Envoyer un email de félicitations pour le certificat"""
    sujet = f'🎓 Félicitations {user.username} ! Votre certificat pour "{cours.titre}"'
    
    message = f"""
Bonjour {user.username},

Félicitations ! 🎉 Vous avez terminé avec succès le cours "{cours.titre}".

Votre certificat est maintenant disponible en téléchargement sur la plateforme.

📌 Lien : http://127.0.0.1:8000/courses/{cours.slug}/

Continuez comme ça ! 💪

L'équipe E-Learning
    """
    
    send_mail(
        sujet,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=True,
    )

def envoyer_email_inscription(user):
    """Envoyer un email de bienvenue après inscription"""
    sujet = f'Bienvenue sur E-Learning, {user.username} !'
    
    message = f"""
Bonjour {user.username},

Bienvenue sur notre plateforme E-Learning ! 🎉

Vous pouvez maintenant :
- 📚 Suivre des cours
- 📝 Créer vos propres cours
- 🤖 Discuter avec notre chatbot intelligent
- 🎓 Obtenir des certificats

Commencez dès maintenant : http://127.0.0.1:8000/

L'équipe E-Learning
    """
    
    send_mail(
        sujet,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=True,
    )

def envoyer_email_cours_publie(cours, instructeur):
    """Envoyer un email quand un cours est publié"""
    sujet = f'✅ Votre cours "{cours.titre}" est maintenant publié !'
    
    message = f"""
Bonjour {instructeur.username},

Votre cours "{cours.titre}" est maintenant disponible sur la plateforme ! 🎉

Les apprenants peuvent maintenant s'y inscrire.

📌 Lien : http://127.0.0.1:8000/courses/{cours.slug}/

Bonne continuation !

L'équipe E-Learning
    """
    
    send_mail(
        sujet,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [instructeur.email],
        fail_silently=True,
    )