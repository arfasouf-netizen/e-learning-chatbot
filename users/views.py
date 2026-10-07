from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json
from .gamification import get_badges, BADGES, get_niveau, get_leaderboard

@login_required
def profile_view(request):
    """Page de profil utilisateur avec gamification"""
    badges_list = []
    badges_keys = get_badges(request.user)
    for key in badges_keys:
        if key in BADGES:
            badges_list.append(BADGES[key])
    
    niveau_info = get_niveau(request.user)
    
    context = {
        'badges_list': badges_list,
        'badges_count': len(badges_list),
        'xp_progression': niveau_info['progression'],
    }
    return render(request, 'users/profile.html', context)

@login_required
def leaderboard_view(request):
    """Page de classement"""
    leaderboard = get_leaderboard(limit=20)
    return render(request, 'users/leaderboard.html', {'leaderboard': leaderboard})

def push_subscribe(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            if request.user.is_authenticated:
                request.user.profile.push_subscription = json.dumps(data)
                request.user.profile.save()
                return JsonResponse({'status': 'success'})
        except:
            pass
    return JsonResponse({'status': 'error'})