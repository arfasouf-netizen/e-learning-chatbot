from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json

@login_required
def profile_view(request):
    """Page de profil utilisateur"""
    return render(request, 'users/profile.html')

def push_subscribe(request):
    """Enregistrer l'abonnement aux notifications push"""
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