"""
Système de gamification : badges, points XP, niveaux
"""

import json
from .models import Profile
from courses.models import Progression, TentativeQuiz, ForumTopic, ForumComment, EvaluationCours

# ===== LISTE DES BADGES =====
BADGES = {
    'premier_cours': {
        'nom': '🌟 Premier pas',
        'description': 'Avoir terminé votre premier cours',
        'icon': '🌟',
        'points': 50
    },
    'dix_lecons': {
        'nom': '📚 Apprenti',
        'description': 'Avoir terminé 10 leçons',
        'icon': '📚',
        'points': 100
    },
    'cinquante_lecons': {
        'nom': '🎓 Érudit',
        'description': 'Avoir terminé 50 leçons',
        'icon': '🎓',
        'points': 500
    },
    'quiz_parfait': {
        'nom': '🧠 Génie des quiz',
        'description': 'Avoir obtenu 100% à un quiz',
        'icon': '🧠',
        'points': 75
    },
    'dix_quiz': {
        'nom': '📝 As du quiz',
        'description': 'Avoir passé 10 quiz',
        'icon': '📝',
        'points': 200
    },
    'certificat': {
        'nom': '🏆 Certifié',
        'description': 'Avoir obtenu un certificat',
        'icon': '🏆',
        'points': 150
    },
    'abonne': {
        'nom': '💎 Abonné',
        'description': 'Avoir un abonnement actif',
        'icon': '💎',
        'points': 100
    },
    'forum_actif': {
        'nom': '💬 Communicateur',
        'description': 'Avoir posté 5 messages sur le forum',
        'icon': '💬',
        'points': 50
    },
    'evaluation': {
        'nom': '⭐ Critique',
        'description': 'Avoir évalué 5 cours',
        'icon': '⭐',
        'points': 50
    }
}

# ===== FONCTIONS =====

def get_badges(user):
    """Récupérer la liste des badges de l'utilisateur"""
    try:
        return json.loads(user.profile.badges) if user.profile.badges else []
    except:
        return []

def add_badge(user, badge_key):
    """Ajouter un badge à un utilisateur"""
    if badge_key not in BADGES:
        return False
    
    badges = get_badges(user)
    if badge_key in badges:
        return False
    
    badges.append(badge_key)
    user.profile.badges = json.dumps(badges)
    
    ajouter_points(user, BADGES[badge_key]['points'])
    
    user.profile.save()
    return True

def ajouter_points(user, points):
    """Ajouter des points XP à un utilisateur"""
    profile = user.profile
    profile.points += points
    
    while profile.points >= profile.xp_prochain_niveau:
        profile.niveau += 1
        profile.xp_prochain_niveau = profile.xp_prochain_niveau * 2
    
    profile.save()

def get_niveau(user):
    """Récupérer le niveau et la progression"""
    profile = user.profile
    xp_dans_niveau = profile.points
    xp_prochain = profile.xp_prochain_niveau
    
    progression = min(100, int((xp_dans_niveau / xp_prochain) * 100))
    
    return {
        'niveau': profile.niveau,
        'points': profile.points,
        'xp_prochain': xp_prochain,
        'progression': progression
    }

def get_leaderboard(limit=10):
    """Récupérer le classement des étudiants"""
    from django.contrib.auth.models import User
    users = User.objects.filter(profile__role='etudiant').order_by('-profile__points')[:limit]
    leaderboard = []
    for user in users:
        leaderboard.append({
            'user': user,
            'points': user.profile.points,
            'niveau': user.profile.niveau,
            'badges': len(get_badges(user))
        })
    return leaderboard

def check_and_award_badges(user):
    """Vérifier et attribuer automatiquement les badges"""
    
    # 1. Badge "premier_cours"
    cours_termines = Progression.objects.filter(
        apprenant=user, 
        statut='termine'
    ).values('lecon__cours').distinct().count()
    if cours_termines >= 1:
        add_badge(user, 'premier_cours')
    
    # 2. Badge "dix_lecons"
    lecons_terminees = Progression.objects.filter(
        apprenant=user, 
        statut='termine'
    ).count()
    if lecons_terminees >= 10:
        add_badge(user, 'dix_lecons')
    
    # 3. Badge "cinquante_lecons"
    if lecons_terminees >= 50:
        add_badge(user, 'cinquante_lecons')
    
    # 4. Badge "quiz_parfait"
    tentatives = TentativeQuiz.objects.filter(apprenant=user, est_reussi=True)
    for tentative in tentatives:
        if tentative.score >= 100:
            add_badge(user, 'quiz_parfait')
            break
    
    # 5. Badge "dix_quiz"
    if TentativeQuiz.objects.filter(apprenant=user).count() >= 10:
        add_badge(user, 'dix_quiz')
    
    # 6. Badge "abonne"
    if user.profile.abonnement_actif:
        add_badge(user, 'abonne')
    
    # 7. Badge "forum_actif"
    topics_count = ForumTopic.objects.filter(auteur=user).count()
    comments_count = ForumComment.objects.filter(auteur=user).count()
    if topics_count + comments_count >= 5:
        add_badge(user, 'forum_actif')
    
    # 8. Badge "evaluation"
    if EvaluationCours.objects.filter(etudiant=user).count() >= 5:
        add_badge(user, 'evaluation')