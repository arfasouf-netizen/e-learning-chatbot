from django.http import JsonResponse
from django.core.cache import cache
from datetime import datetime, timedelta
from .models import ConnexionLog

# ============================================================
# RATE LIMITING (Limitation des requêtes)
# ============================================================

class RateLimitMiddleware:
    """
    Middleware pour limiter le nombre de requêtes par minute
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Appliquer seulement sur certaines routes
        if self.should_rate_limit(request):
            client_ip = self.get_client_ip(request)
            cache_key = f'rate_limit_{client_ip}'
            
            # Récupérer le compteur
            count = cache.get(cache_key, 0)
            
            if count >= 60:  # 60 requêtes par minute
                return JsonResponse({
                    'error': 'Trop de requêtes. Veuillez patienter une minute.'
                }, status=429)
            
            # Incrémenter le compteur
            cache.set(cache_key, count + 1, 60)
        
        response = self.get_response(request)
        
        # Ajouter des en-têtes de sécurité
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['Referrer-Policy'] = 'same-origin'
        
        return response
    
    def should_rate_limit(self, request):
        """Déterminer si la requête doit être limitée"""
        if request.path.startswith('/static/'):
            return False
        if request.path.startswith('/media/'):
            return False
        if request.path.startswith('/admin/'):
            return False
        if request.path in ['/', '/login/', '/register/', '/logout/']:
            return True
        if request.path.startswith('/chatbot/'):
            return True
        return False
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


# ============================================================
# MIDDLEWARE DE LOG DES CONNEXIONS (existants)
# ============================================================

class ConnexionLogMiddleware:
    """Middleware pour enregistrer les connexions"""
    
    EXCLUDED_PATHS = [
        r'^/static/',
        r'^/media/',
        r'^/favicon\.ico',
        r'^/__debug__/',
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        if self.should_log(request) and not request.path.startswith('/admin/'):
            try:
                ConnexionLog.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:255],
                    page_visited=request.path[:255],
                )
            except:
                pass
        
        return response
    
    def should_log(self, request):
        import re
        for pattern in self.EXCLUDED_PATHS:
            if re.match(pattern, request.path):
                return False
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return False
        
        if request.method == 'POST':
            return False
        
        return True
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip