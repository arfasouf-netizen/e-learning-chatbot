from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notification

@login_required
def liste_notifications(request):
    """Affiche toutes les notifications de l'utilisateur connecté"""
    notifications = Notification.objects.filter(user=request.user)
    non_lues = notifications.filter(lu=False).count()
    context = {
        'notifications': notifications,
        'non_lues': non_lues,
    }
    return render(request, 'notifications/liste.html', context)

@login_required
def marquer_lue(request, notif_id):
    """Marquer une notification comme lue (via AJAX ou POST)"""
    notification = get_object_or_404(Notification, id=notif_id, user=request.user)
    notification.marquer_lu()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})
    return redirect(request.META.get('HTTP_REFERER', 'core:index'))

@login_required
def marquer_toutes_lues(request):
    """Marquer toutes les notifications comme lues"""
    Notification.objects.filter(user=request.user, lu=False).update(lu=True)
    return redirect('notifications:liste')

@login_required
def count_non_lues(request):
    """Retourne le nombre de notifications non lues (pour AJAX)"""
    count = Notification.objects.filter(user=request.user, lu=False).count()
    return JsonResponse({'count': count})