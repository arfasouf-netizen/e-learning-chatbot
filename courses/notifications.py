"""
Système de notifications par email
"""

from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.contrib.auth.models import User
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# ============================================================
# EMAIL DE BIENVENUE
# ============================================================

def envoyer_email_inscription(user):
    """Envoyer un email de bienvenue après inscription"""
    sujet = f'Bienvenue sur E-Learning, {user.username} ! 🎉'
    
    # Message HTML
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .header {{ background: linear-gradient(135deg, #4F46E5, #7C3AED); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .footer {{ background: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
            .btn {{ background: #4F46E5; color: white; padding: 10px 25px; text-decoration: none; border-radius: 5px; display: inline-block; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🎓 Bienvenue sur E-Learning !</h1>
        </div>
        <div class="content">
            <h2>Bonjour {user.first_name or user.username},</h2>
            <p>Nous sommes ravis de vous accueillir sur notre plateforme E-Learning !</p>
            <p>Vous pouvez dès maintenant :</p>
            <ul>
                <li>📚 Suivre des cours</li>
                <li>📝 Créer vos propres cours (si vous êtes enseignant)</li>
                <li>🤖 Discuter avec notre chatbot intelligent</li>
                <li>🎓 Obtenir des certificats</li>
            </ul>
            <p style="text-align: center;">
                <a href="https://soufianou.pythonanywhere.com/" class="btn">Commencer l'aventure</a>
            </p>
        </div>
        <div class="footer">
            <p>© 2026 E-Learning - Plateforme d'apprentissage en ligne</p>
            <p>Développé au Cameroun 🇨🇲</p>
        </div>
    </body>
    </html>
    """
    
    # Message texte (fallback)
    message_texte = f"""
    Bonjour {user.first_name or user.username},

    Bienvenue sur notre plateforme E-Learning ! 🎉

    Vous pouvez dès maintenant :
    - 📚 Suivre des cours
    - 📝 Créer vos propres cours
    - 🤖 Discuter avec notre chatbot intelligent
    - 🎓 Obtenir des certificats

    Commencez dès maintenant : https://soufianou.pythonanywhere.com/

    L'équipe E-Learning
    """
    
    try:
        email = EmailMultiAlternatives(
            sujet,
            message_texte,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        logger.info(f"✅ Email de bienvenue envoyé à {user.email}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur email bienvenue : {str(e)}")
        return False

# ============================================================
# EMAIL DE CONFIRMATION DE PAIEMENT
# ============================================================

def envoyer_email_paiement(user, abonnement):
    """Envoyer un email de confirmation de paiement"""
    sujet = f'✅ Paiement confirmé - Abonnement {abonnement.nom}'
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .header {{ background: #10B981; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .footer {{ background: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
            .btn {{ background: #4F46E5; color: white; padding: 10px 25px; text-decoration: none; border-radius: 5px; display: inline-block; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>💳 Paiement confirmé !</h1>
        </div>
        <div class="content">
            <h2>Bonjour {user.first_name or user.username},</h2>
            <p>Votre paiement pour l'abonnement <strong>"{abonnement.nom}"</strong> a été confirmé avec succès !</p>
            <p>Votre abonnement est actif jusqu'au <strong>{user.profile.abonnement_fin.strftime('%d/%m/%Y')}</strong>.</p>
            <p>Profitez de tous les cours et fonctionnalités de la plateforme !</p>
            <p style="text-align: center;">
                <a href="https://soufianou.pythonanywhere.com/courses/" class="btn">Accéder aux cours</a>
            </p>
        </div>
        <div class="footer">
            <p>© 2026 E-Learning</p>
        </div>
    </body>
    </html>
    """
    
    message_texte = f"""
    Bonjour {user.first_name or user.username},

    Votre paiement pour l'abonnement "{abonnement.nom}" a été confirmé.

    Votre abonnement est actif jusqu'au {user.profile.abonnement_fin.strftime('%d/%m/%Y')}.

    Profitez de tous les cours et fonctionnalités de la plateforme !

    L'équipe E-Learning
    """
    
    try:
        email = EmailMultiAlternatives(
            sujet,
            message_texte,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        logger.info(f"✅ Email de paiement envoyé à {user.email}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur email paiement : {str(e)}")
        return False

# ============================================================
# EMAIL DE CERTIFICAT
# ============================================================

def envoyer_email_certificat(user, cours):
    """Envoyer un email de félicitations pour le certificat"""
    sujet = f'🎓 Félicitations {user.first_name or user.username} ! Votre certificat pour "{cours.titre}"'
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .header {{ background: linear-gradient(135deg, #F59E0B, #EF4444); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .footer {{ background: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
            .btn {{ background: #4F46E5; color: white; padding: 10px 25px; text-decoration: none; border-radius: 5px; display: inline-block; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🏆 Félicitations !</h1>
        </div>
        <div class="content">
            <h2>Bonjour {user.first_name or user.username},</h2>
            <p>Nous sommes fiers de vous annoncer que vous avez terminé avec succès le cours :</p>
            <h2 style="color: #4F46E5;">"{cours.titre}"</h2>
            <p>Votre certificat est maintenant disponible en téléchargement sur la plateforme.</p>
            <p style="text-align: center;">
                <a href="https://soufianou.pythonanywhere.com/courses/{cours.slug}/" class="btn">Voir mon certificat</a>
            </p>
        </div>
        <div class="footer">
            <p>© 2026 E-Learning</p>
        </div>
    </body>
    </html>
    """
    
    message_texte = f"""
    Bonjour {user.first_name or user.username},

    Félicitations ! 🎉 Vous avez terminé avec succès le cours "{cours.titre}".

    Votre certificat est maintenant disponible en téléchargement sur la plateforme.

    Lien : https://soufianou.pythonanywhere.com/courses/{cours.slug}/

    L'équipe E-Learning
    """
    
    try:
        email = EmailMultiAlternatives(
            sujet,
            message_texte,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        logger.info(f"✅ Email de certificat envoyé à {user.email}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur email certificat : {str(e)}")
        return False

# ============================================================
# EMAIL DE PUBLICATION DE COURS
# ============================================================

def envoyer_email_cours_publie(cours, instructeur):
    """Envoyer un email quand un cours est publié"""
    sujet = f'✅ Votre cours "{cours.titre}" est maintenant publié !'
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .header {{ background: linear-gradient(135deg, #10B981, #059669); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .footer {{ background: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
            .btn {{ background: #4F46E5; color: white; padding: 10px 25px; text-decoration: none; border-radius: 5px; display: inline-block; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📚 Cours publié !</h1>
        </div>
        <div class="content">
            <h2>Bonjour {instructeur.first_name or instructeur.username},</h2>
            <p>Votre cours <strong>"{cours.titre}"</strong> est maintenant disponible sur la plateforme ! 🎉</p>
            <p>Les apprenants peuvent maintenant s'y inscrire.</p>
            <p style="text-align: center;">
                <a href="https://soufianou.pythonanywhere.com/courses/{cours.slug}/" class="btn">Voir mon cours</a>
            </p>
            <p>Partagez le lien avec vos étudiants !</p>
        </div>
        <div class="footer">
            <p>© 2026 E-Learning</p>
        </div>
    </body>
    </html>
    """
    
    message_texte = f"""
    Bonjour {instructeur.first_name or instructeur.username},

    Votre cours "{cours.titre}" est maintenant disponible sur la plateforme ! 🎉

    Les apprenants peuvent maintenant s'y inscrire.

    Lien : https://soufianou.pythonanywhere.com/courses/{cours.slug}/

    L'équipe E-Learning
    """
    
    try:
        email = EmailMultiAlternatives(
            sujet,
            message_texte,
            settings.DEFAULT_FROM_EMAIL,
            [instructeur.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        logger.info(f"✅ Email de publication envoyé à {instructeur.email}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur email publication : {str(e)}")
        return False

# ============================================================
# EMAIL DE RAPPEL
# ============================================================

def envoyer_email_rappel(user, cours):
    """Envoyer un email de rappel pour un cours non terminé"""
    sujet = f'📖 Rappel : Continuez votre cours "{cours.titre}"'
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .header {{ background: #F59E0B; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .footer {{ background: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
            .btn {{ background: #4F46E5; color: white; padding: 10px 25px; text-decoration: none; border-radius: 5px; display: inline-block; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📖 N'abandonnez pas !</h1>
        </div>
        <div class="content">
            <h2>Bonjour {user.first_name or user.username},</h2>
            <p>Vous avez commencé le cours <strong>"{cours.titre}"</strong> mais vous ne l'avez pas encore terminé.</p>
            <p>Rappelez-vous : chaque effort compte ! 💪</p>
            <p style="text-align: center;">
                <a href="https://soufianou.pythonanywhere.com/courses/{cours.slug}/" class="btn">Continuer le cours</a>
            </p>
        </div>
        <div class="footer">
            <p>© 2026 E-Learning</p>
        </div>
    </body>
    </html>
    """
    
    message_texte = f"""
    Bonjour {user.first_name or user.username},

    Vous avez commencé le cours "{cours.titre}" mais vous ne l'avez pas encore terminé.

    Reprenez votre cours : https://soufianou.pythonanywhere.com/courses/{cours.slug}/

    L'équipe E-Learning
    """
    
    try:
        email = EmailMultiAlternatives(
            sujet,
            message_texte,
            settings.DEFAULT_FROM_EMAIL,
            [user.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        logger.info(f"✅ Email de rappel envoyé à {user.email}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur email rappel : {str(e)}")
        return False

# ============================================================
# ENVOYER DES RAPPELS AUTOMATIQUES (commande)
# ============================================================

def envoyer_rappels_automatiques():
    """Envoyer des rappels aux utilisateurs qui ont des cours en cours"""
    from courses.models import Progression, Cours
    
    # Trouver les utilisateurs qui ont commencé un cours il y a plus de 7 jours
    date_limite = datetime.now() - timedelta(days=7)
    
    progressions = Progression.objects.filter(
        statut='en_cours',
        derniere_visite__lte=date_limite
    ).select_related('apprenant', 'lecon__cours')
    
    envoyes = 0
    for prog in progressions:
        if envoyer_email_rappel(prog.apprenant, prog.lecon.cours):
            envoyes += 1
    
    return envoyes