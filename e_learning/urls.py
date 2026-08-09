from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('courses/', include('courses.urls')),
    path('chatbot/', include('chatbot_app.urls')),
    path('users/', include('users.urls')),  # ⚠️ AJOUTEZ CETTE LIGNE
]

# Servir les fichiers média en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    # ===== STRIPE =====
STRIPE_PUBLIC_KEY = 'pk_test_51Q8kFiGSukfGDSC9GLfNvZ3NTVPPJMP9q8Q5b2JIQ1T91Fls2vY1BfU0NSeQnlBfDgn61evvYV49Z8BPP52idzM100N4lVxTob'
STRIPE_SECRET_KEY = 'sk_test_51Q8kFiGSukfGDSC9ecGZLRNDSfYhQxgOOamhKcCz1hW6idzKCOc5Ajcgf2eMQThmpnw6D8uzhLm1dIjyx0mOMslK00IBrGTc5Y'