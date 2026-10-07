from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from django.contrib.auth.models import User
from .models import Cours, Categorie, Lecon
# ========== IMPORTS ==========
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.db.models import Count, Avg, Q, Max  # 👈 AJOUT DE Max
from datetime import datetime, timedelta
import json
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from .models import (
    Cours, Categorie, Lecon, Progression, Quiz, Question, Reponse, TentativeQuiz,
    ForumTopic, ForumComment, EvaluationCours, ChatRoom, ChatMessage
)
from .notifications import envoyer_email_certificat, envoyer_email_cours_publie
from users.decorators import teacher_required, admin_required
from users.models import Paiement, TransactionMobileMoney

# ... le reste du code reste inchangé
class CoursResource(resources.ModelResource):
    categorie = fields.Field(
        column_name='categorie',
        attribute='categorie',
        widget=ForeignKeyWidget(Categorie, field='nom')
    )
    instructeur = fields.Field(
        column_name='instructeur',
        attribute='instructeur',
        widget=ForeignKeyWidget(User, field='username')
    )

    class Meta:
        model = Cours
        import_id_fields = ['slug']
        fields = ('titre', 'description', 'categorie', 'niveau', 'slug', 'est_publie', 'instructeur')
        export_order = ('titre', 'description', 'categorie', 'niveau', 'slug', 'est_publie', 'instructeur')

class LeconResource(resources.ModelResource):
    cours = fields.Field(
        column_name='cours',
        attribute='cours',
        widget=ForeignKeyWidget(Cours, field='slug')
    )

    class Meta:
        model = Lecon
        import_id_fields = ['id']
        fields = ('cours', 'titre', 'description', 'type', 'contenu', 'video_url', 'ordre')
        export_order = ('cours', 'titre', 'description', 'type', 'contenu', 'video_url', 'ordre')