from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
import json
import random
import os
import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from openai import OpenAI

from .knowledge import get_response_by_keywords
from .training import get_learned_response, learn_new_response, get_all_learned
from courses.models import Cours, Lecon, Progression, TentativeQuiz


# ============================================================
# FONCTION API OPENAI
# ============================================================

def get_ai_response(message):
    """Utiliser l'API OpenAI pour générer une réponse intelligente"""
    try:
        if not hasattr(settings, 'OPENAI_API_KEY') or not settings.OPENAI_API_KEY:
            return None

        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Tu es Arfa_educ, un assistant pédagogique intelligent et bienveillant "
                        "pour une plateforme E-Learning. Tu aides les étudiants à apprendre, "
                        "tu réponds à leurs questions sur les cours, tu les guides dans leur "
                        "parcours d'apprentissage. Tes réponses sont claires, pédagogiques, "
                        "encourageantes et adaptées au niveau de l'utilisateur. "
                        "Tu utilises des emojis pour rendre tes messages plus vivants."
                    )
                },
                {"role": "user", "content": message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content

    except Exception as e:
        print(f"❌ Erreur OpenAI : {str(e)}")
        return None


# ============================================================
# RECHERCHE DANS LES COURS
# ============================================================

def search_in_courses(query, user):
    """Chercher une réponse dans les cours et leçons"""
    from courses.models import Cours, Lecon
    
    results = []
    
    cours = Cours.objects.filter(
        est_publie=True,
        titre__icontains=query
    ).only('titre', 'description', 'slug')[:3]
    
    for c in cours:
        results.append(f"📚 **{c.titre}** : {c.description[:150]}...")
    
    lecons = Lecon.objects.filter(
        cours__est_publie=True,
        titre__icontains=query
    ).select_related('cours').only('titre', 'description', 'cours__titre')[:3]
    
    for lecon in lecons:
        results.append(f"📖 **{lecon.titre}** (dans {lecon.cours.titre}) : {lecon.description[:150]}...")
    
    lecons_contenu = Lecon.objects.filter(
        cours__est_publie=True,
        contenu__icontains=query,
        type='texte'
    ).select_related('cours').only('titre', 'contenu', 'cours__titre')[:3]
    
    for lecon in lecons_contenu:
        content = lecon.contenu[:200]
        results.append(f"📝 **Extrait de {lecon.titre}** : {content}...")
    
    if results:
        return "🔍 **Voici ce que j'ai trouvé dans les cours :**\n\n" + "\n\n".join(results)
    
    return None


# ============================================================
# VUES PRINCIPALES
# ============================================================

@login_required
def chat_view(request):
    """Page du chatbot"""
    # Initialiser la conversation si elle n'existe pas
    if 'chat_messages' not in request.session:
        request.session['chat_messages'] = []
    return render(request, 'chatbot/chatbot.html')


@login_required
def chat_response(request):
    """API de réponse du chatbot"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            user = request.user
            
            # Sauvegarder le message de l'utilisateur
            if 'chat_messages' not in request.session:
                request.session['chat_messages'] = []
            request.session['chat_messages'].append({
                'sender': 'user',
                'text': message
            })
            
            reponse = get_intelligent_response(message, user)
            
            # Sauvegarder la réponse du bot
            request.session['chat_messages'].append({
                'sender': 'bot',
                'text': reponse
            })
            request.session.modified = True
            
            return JsonResponse({
                'status': 'success',
                'response': reponse
            })
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'response': 'Désolé, une erreur est survenue. Veuillez réessayer.'
            })
    
    return JsonResponse({'status': 'error', 'response': 'Méthode non autorisée'})


# ============================================================
# LOGIQUE DE RÉPONSE INTELLIGENTE
# ============================================================

def get_intelligent_response(message, user):
    """Logique de réponse intelligente du chatbot"""
    message_lower = message.lower()
    
    # ===== 1. SALUTATIONS =====
    if any(word in message_lower for word in ['bonjour', 'salut', 'coucou', 'hello', 'hey', 'yo']):
        reponses = [
            f"Bonjour {user.username} ! 👋 Je suis Arfa_educ, votre assistant pédagogique. Comment puis-je vous aider ?",
            f"Salut {user.username} ! Ravie de vous voir. Que puis-je faire pour vous ?",
            f"Bonjour {user.username} ! Prêt à apprendre aujourd'hui ? Je suis là pour vous guider !"
        ]
        return random.choice(reponses)
    
    # ===== 2. PRÉSENTATION =====
    if any(word in message_lower for word in ['qui es-tu', 'tu es qui', 'présente-toi', 'ton nom']):
        return """🤖 Je suis **Arfa_educ**, votre assistant pédagogique intelligent !
        
Mes capacités :
- 📚 Vous aider à trouver des cours
- 📊 Suivre votre progression
- 💡 Vous donner des conseils d'apprentissage
- ❓ Répondre à vos questions sur les cours (Python, Java, Web, IA, etc.)
- 🎯 Vous recommander des formations

Je m'améliore à chaque conversation ! """
    
    # ===== 3. REMERCIEMENTS =====
    if any(word in message_lower for word in ['merci', 'thanks', 'thank']):
        reponses = [
            "Avec plaisir ! 😊 N'hésitez pas si vous avez d'autres questions.",
            "De rien ! Je suis là pour vous aider. Bonne continuation ! 🎓",
            "Merci à vous ! C'est un plaisir de vous accompagner dans votre apprentissage."
        ]
        return random.choice(reponses)
    
    # ===== 4. AIDE =====
    if any(word in message_lower for word in ['aide', 'help', 'que faire', 'commencer']):
        return """
        🤖 **Je peux vous aider avec :**
        
        📚 **Cours** : Trouver, créer ou suivre des cours
        📊 **Progression** : Voir votre avancement
        💡 **Conseils** : Recommandations d'apprentissage
        ❓ **Questions** : Répondre à vos interrogations
        🎯 **Objectifs** : Vous fixer des objectifs
        
        Dites-moi ce dont vous avez besoin ! 😊
        """
    
    # ===== 5. CONNAISSANCES APPRISES =====
    learned_response = get_learned_response(message_lower)
    if learned_response:
        return learned_response
    
    # ===== 6. RECHERCHE DANS LES COURS =====
    course_search = search_in_courses(message_lower, user)
    if course_search:
        return course_search
    
    # ===== 7. BASE DE CONNAISSANCES STATIQUE =====
    kb_response = get_response_by_keywords(message_lower)
    if kb_response:
        return kb_response
    
    # ===== 8. DONNÉES DE LA PLATEFORME =====
    # 8.1 Mes cours
    if any(word in message_lower for word in ['mes cours', 'mes formations', 'mes leçons']):
        cours = Cours.objects.filter(instructeur=user)
        if cours.exists():
            cours_list = "\n".join([f"   • {c.titre} ({c.lecons.count()} leçons)" for c in cours[:5]])
            if cours.count() > 5:
                return f"📚 **Vos cours** :\n\n{cours_list}\n\nEt d'autres...\n\nVoulez-vous en savoir plus sur un cours spécifique ?"
            else:
                return f"📚 **Vos cours** :\n\n{cours_list}\n\nVoulez-vous en savoir plus sur un cours spécifique ?"
        else:
            return "📚 Vous n'avez pas encore créé de cours. Cliquez sur 'Créer un cours' dans le menu pour commencer !"
    
    # 8.2 Progression
    if any(word in message_lower for word in ['progression', 'avancement', 'ou j en suis', 'statut']):
        progressions = Progression.objects.filter(apprenant=user)
        total = progressions.count()
        termines = progressions.filter(statut='termine').count()
        en_cours = progressions.filter(statut='en_cours').count()
        
        if total > 0:
            pourcentage = round(termines/total*100)
            return f"""📊 **Votre progression** :
            
- ✅ Terminées : {termines} leçons
- 🔄 En cours : {en_cours} leçons
- 📝 Total : {total} leçons
- 🎯 Progression : {pourcentage}%

Continuez comme ça ! 💪"""
        else:
            return "📊 Vous n'avez pas encore commencé de cours. Allez dans la section 'Cours' pour commencer à apprendre !"
    
    # 8.3 Recommandations
    if any(word in message_lower for word in ['recommandation', 'conseil', 'suggestion', 'quoi apprendre']):
        cours_disponibles = Cours.objects.filter(est_publie=True).order_by('?')[:3]
        if cours_disponibles.exists():
            recommandations = "\n".join([f"   • {c.titre} (Niveau : {c.get_niveau_display()})" for c in cours_disponibles])
            return f"💡 **Je vous recommande ces cours :**\n\n{recommandations}\n\nQu'en pensez-vous ? Voulez-vous plus de détails sur l'un d'eux ?"
        else:
            return "💡 Pour l'instant, aucun cours n'est disponible. Créez votre premier cours ou attendez que d'autres instructeurs en ajoutent !"
    
    # 8.4 Quiz
    if any(word in message_lower for word in ['quiz', 'test', 'évaluation']):
        tentatives = TentativeQuiz.objects.filter(apprenant=user).order_by('-date_tentative')[:3]
        if tentatives.exists():
            quiz_list = "\n".join([f"   • {t.quiz.titre} : {t.score}% {'✅' if t.est_reussi else '❌'}" for t in tentatives])
            return f"📝 **Vos derniers quiz :**\n\n{quiz_list}\n\nContinuez à vous entraîner ! 💪"
        else:
            return "📝 Vous n'avez pas encore passé de quiz. Allez dans un cours et cherchez les quiz pour tester vos connaissances !"
    
    # 8.5 Abonnement
    if any(word in message_lower for word in ['abonnement', 'abonnement actif', 'mon abonnement']):
        if user.profile.abonnement_actif:
            return f"✅ Votre abonnement est actif jusqu'au {user.profile.abonnement_fin.strftime('%d/%m/%Y')}."
        else:
            return "📋 Vous n'avez pas d'abonnement actif. Allez dans la section 'Abonnements' pour souscrire à un forfait."
    
    # 8.6 Certificat
    if any(word in message_lower for word in ['certificat', 'obtenir un certificat']):
        cours_termines = []
        for cours in Cours.objects.all():
            lecons = cours.lecons.all()
            toutes_terminees = True
            for lecon in lecons:
                prog = Progression.objects.filter(apprenant=user, lecon=lecon).first()
                if not prog or prog.statut != 'termine':
                    toutes_terminees = False
                    break
            if toutes_terminees and lecons.exists():
                cours_termines.append(cours.titre)
        
        if cours_termines:
            return f"🎓 Vous avez terminé les cours suivants : {', '.join(cours_termines)}. Vous pouvez télécharger vos certificats depuis la page de chaque cours."
        else:
            return "📚 Vous n'avez pas encore terminé de cours. Continuez votre apprentissage pour obtenir vos certificats !"
    
    # ===== 9. UTILISATION DE L'IA OPENAI =====
    ai_response = get_ai_response(message)
    if ai_response:
        return ai_response
    
    # ===== 10. RÉPONSE PAR DÉFAUT =====
    reponses_defaut = [
        f"🤔 Je n'ai pas bien compris votre question, {user.username}. Pouvez-vous reformuler ?",
        "😊 Je suis encore en apprentissage. Essayez de poser votre question différemment, je vous aiderai du mieux que je peux !",
        f"💡 Je peux répondre à des questions sur : Python, Java, JavaScript, SQL, Django, l'IA, les réseaux, la cybersécurité, ou les conseils d'étude. Que voulez-vous savoir ?",
        "🤖 Je suis conçu pour vous aider dans votre apprentissage. Posez-moi des questions sur vos cours, votre progression, ou même des sujets généraux !",
        "📚 Dites-moi ce que vous voulez apprendre, je vous orienterai vers les bons cours !"
    ]
    return random.choice(reponses_defaut)


# ============================================================
# ENSEIGNER AU CHATBOT (POUR ADMIN)
# ============================================================

@login_required
def teach_bot(request):
    """Page pour enseigner de nouvelles choses au chatbot (admin seulement)"""
    if not request.user.is_superuser:
        messages.error(request, "❌ Seul l'administrateur peut enseigner de nouvelles choses au chatbot.")
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        question = request.POST.get('question')
        answer = request.POST.get('answer')
        
        if question and answer:
            learn_new_response(question, answer)
            messages.success(request, f"✅ Le chatbot a appris : '{question}'")
        else:
            messages.error(request, "❌ Veuillez remplir les deux champs.")
    
    learned_data = get_all_learned()
    
    return render(request, 'chatbot/teach.html', {'learned_data': learned_data})


# ============================================================
# GESTION DES FICHIERS (PDF, IMAGE, etc.)
# ============================================================

@login_required
def upload_file(request):
    """Gérer l'upload de fichiers (PDF, image)"""
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        file_type = request.POST.get('type', 'file')
        
        allowed_pdf = ['application/pdf']
        allowed_images = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        
        if file_type == 'pdf' and uploaded_file.content_type not in allowed_pdf:
            return JsonResponse({'error': 'Format PDF uniquement'}, status=400)
        
        if file_type in ['image', 'camera'] and uploaded_file.content_type not in allowed_images:
            return JsonResponse({'error': 'Format image uniquement'}, status=400)
        
        from django.conf import settings
        
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, uploaded_file.name)
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        return JsonResponse({
            'success': True,
            'message': f'Fichier {uploaded_file.name} téléchargé avec succès',
            'file_url': f'/media/uploads/{uploaded_file.name}'
        })
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


# ============================================================
# FEEDBACK SUR LES RÉPONSES (LIKE / DISLIKE)
# ============================================================

@login_required
def feedback(request):
    """Enregistrer un feedback (like/dislike) sur une réponse"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message_id = data.get('message_id')
            feedback_type = data.get('type')
            message_text = data.get('text')
            
            # Ici vous pouvez enregistrer dans la base de données
            # Exemple : Feedback.objects.create(user=request.user, message=message_text, type=feedback_type)
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    
    return JsonResponse({'status': 'error'}, status=405)


# ============================================================
# EXPORT DES CONVERSATIONS
# ============================================================

@login_required
def export_conversation(request, format_type='txt'):
    """
    Exporter la conversation du chatbot en PDF ou TXT
    format_type: 'txt' ou 'pdf'
    """
    from datetime import datetime
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm

    # Récupérer les messages de la session actuelle
    messages = request.session.get('chat_messages', [])
    
    if not messages:
        messages = [
            {'sender': 'bot', 'text': 'Aucune conversation à exporter. Commencez à discuter avec Arfa_educ !'}
        ]
    
    # Créer un nom de fichier avec la date
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    username = request.user.username
    
    if format_type == 'txt':
        # ===== EXPORT EN TEXTE =====
        content = f"""
╔══════════════════════════════════════════════════════════╗
║                  CONVERSATION AVEC ARFA_EDUC             ║
╚══════════════════════════════════════════════════════════╝

Utilisateur : {username}
Date : {datetime.now().strftime('%d/%m/%Y à %H:%M')}
Nombre de messages : {len(messages)}

{'═' * 60}

"""
        for msg in messages:
            sender = "🤖 Arfa_educ" if msg.get('sender') == 'bot' else "👤 Vous"
            content += f"\n[{sender}] :\n{msg.get('text', '')}\n"
            content += f"{'─' * 40}\n"
        
        content += f"\n{'═' * 60}\n"
        content += "Fin de la conversation - E-Learning Chatbot\n"
        
        response = HttpResponse(content, content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename=conversation_{username}_{date_str}.txt'
        return response
    
    elif format_type == 'pdf':
        # ===== EXPORT EN PDF =====
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer, 
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        
        styles = getSampleStyleSheet()
        
        # Style pour le titre
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#4F46E5'),
            alignment=1,  # Center
            spaceAfter=20,
        )
        
        # Style pour les messages
        bot_style = ParagraphStyle(
            'BotStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#1F2937'),
            leftIndent=10,
            spaceBefore=8,
            spaceAfter=4,
        )
        
        user_style = ParagraphStyle(
            'UserStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#4F46E5'),
            rightIndent=10,
            spaceBefore=8,
            spaceAfter=4,
        )
        
        # Style pour les métadonnées
        meta_style = ParagraphStyle(
            'MetaStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.grey,
            alignment=1,
        )
        
        elements = []
        
        # Titre
        elements.append(Paragraph("📄 Conversation avec Arfa_educ", title_style))
        elements.append(Spacer(1, 0.3*cm))
        
        # Métadonnées
        elements.append(Paragraph(f"Utilisateur : {username}", meta_style))
        elements.append(Paragraph(f"Date : {datetime.now().strftime('%d/%m/%Y à %H:%M')}", meta_style))
        elements.append(Paragraph(f"Nombre de messages : {len(messages)}", meta_style))
        elements.append(Spacer(1, 0.5*cm))
        
        # Séparateur
        elements.append(Paragraph("─" * 80, styles['Normal']))
        elements.append(Spacer(1, 0.3*cm))
        
        # Messages
        for msg in messages:
            sender = "🤖 Arfa_educ" if msg.get('sender') == 'bot' else "👤 Vous"
            text = msg.get('text', '')
            
            if msg.get('sender') == 'bot':
                elements.append(Paragraph(f"<b>{sender}</b> :", bot_style))
                elements.append(Paragraph(text, bot_style))
            else:
                elements.append(Paragraph(f"<b>{sender}</b> :", user_style))
                elements.append(Paragraph(text, user_style))
            
            elements.append(Spacer(1, 0.2*cm))
            elements.append(Paragraph("─" * 60, styles['Normal']))
            elements.append(Spacer(1, 0.2*cm))
        
        # Pied de page
        elements.append(Spacer(1, 0.5*cm))
        elements.append(Paragraph("Fin de la conversation - E-Learning Chatbot", meta_style))
        
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename=conversation_{username}_{date_str}.pdf'
        return response
    
    else:
        messages.error(request, "❌ Format invalide.")
        return redirect('chatbot:chat')


        # chatbot/views.py
from django.shortcuts import render

def chat(request):
    return render(request, 'chatbot/chat.html')