# users/admin.py

from django.contrib.admin import AdminSite
from django.contrib.auth.models import User
from django.contrib import admin
from .models import Abonnement, Profile, Paiement, TransactionMobileMoney

# Importez vos modèles d'autres applications (si vous voulez les afficher)
try:
    from courses.models import Cours
except ImportError:
    Cours = None

try:
    from documents.models import Document
except ImportError:
    Document = None


class CustomAdminSite(AdminSite):
    site_header = "Administration E-Learning"
    site_title = "E-Learning Admin"
    index_title = "Tableau de bord"

    # Pas de surcharge de index() pour ne pas passer de statistiques


# Créer une instance du site personnalisé
admin_site = CustomAdminSite(name='myadmin')

# Enregistrer les modèles sur ce site (si vous voulez qu'ils apparaissent)
admin_site.register(User)
admin_site.register(Profile)
admin_site.register(Abonnement)
admin_site.register(Paiement)
admin_site.register(TransactionMobileMoney)
if Cours:
    admin_site.register(Cours)
if Document:
    admin_site.register(Document)