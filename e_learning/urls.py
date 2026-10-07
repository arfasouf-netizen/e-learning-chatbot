# e_learning/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

# Importez votre site personnalisé
from users.admin import admin_site

urlpatterns = [
    path('admin/', admin_site.urls),  # Utilisez admin_site

    path('accounts/login/', RedirectView.as_view(url='/login/', permanent=False)),

    path('', include('core.urls')),
    path('users/', include('users.urls')),
    path('courses/', include('courses.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('blog/', include('blog.urls')),
    path('notifications/', include('notifications.urls')),
    path('documents/', include('documents.urls')),
    path('api/blog/', include('blog.api_urls')),
    path('api/', include('notifications.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)