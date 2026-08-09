# ========== IMPORTS ==========
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.db.models import Count, Avg, Q
from datetime import datetime, timedelta
import json
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, inch
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

from .models import (
    Cours, Categorie, Lecon, Progression, Quiz, Question, Reponse, TentativeQuiz,
    ForumTopic, ForumComment, EvaluationCours
)
from .notifications import envoyer_email_certificat, envoyer_email_cours_publie
from users.decorators import teacher_required, admin_required
from users.models import Paiement, TransactionMobileMoney

# ========== COURS ==========

@login_required
def course_list(request):
    """Liste des cours publiés"""
    cours = Cours.objects.filter(est_publie=True).order_by('-created_at')
    return render(request, 'courses/course_list.html', {'cours': cours})

@login_required
def course_detail(request, slug):
    """Détail d'un cours"""
    cours = get_object_or_404(Cours, slug=slug, est_publie=True)
    lecons = cours.lecons.all().order_by('ordre')
    
    evaluations = EvaluationCours.objects.filter(cours=cours)
    note_moyenne = evaluations.aggregate(Avg('note'))['note__avg']
    if note_moyenne:
        note_moyenne = round(note_moyenne, 1)
    
    deja_evalue = False
    if request.user.is_authenticated:
        deja_evalue = EvaluationCours.objects.filter(cours=cours, etudiant=request.user).exists()
    
    return render(request, 'courses/course_detail.html', {
        'cours': cours,
        'lecons': lecons,
        'note_moyenne': note_moyenne,
        'deja_evalue': deja_evalue,
        'evaluations': evaluations[:5]
    })

@login_required
@teacher_required
def course_create(request):
    """Créer un nouveau cours (réservé aux enseignants)"""
    if request.method == 'POST':
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        categorie_id = request.POST.get('categorie')
        niveau = request.POST.get('niveau')
        
        categorie = None
        if categorie_id:
            categorie = get_object_or_404(Categorie, id=categorie_id)
        
        cours = Cours.objects.create(
            titre=titre,
            description=description,
            categorie=categorie,
            niveau=niveau,
            instructeur=request.user,
            est_publie=False
        )
        messages.success(request, f'✅ Cours "{titre}" créé avec succès !')
        return redirect('courses:course_detail', slug=cours.slug)
    
    categories = Categorie.objects.all()
    return render(request, 'courses/course_form.html', {'categories': categories})

@login_required
@teacher_required
def my_courses(request):
    """Mes cours créés (enseignant)"""
    cours = Cours.objects.filter(instructeur=request.user).order_by('-created_at')
    return render(request, 'courses/my_courses.html', {'cours': cours})

@login_required
@teacher_required
def add_lecon(request, cours_id):
    """Ajouter une leçon à un cours (enseignant)"""
    cours = get_object_or_404(Cours, id=cours_id, instructeur=request.user)
    
    if request.method == 'POST':
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        type_lecon = request.POST.get('type')
        contenu = request.POST.get('contenu')
        video_url = request.POST.get('video_url')
        ordre = request.POST.get('ordre', 0)
        
        Lecon.objects.create(
            cours=cours,
            titre=titre,
            description=description,
            type=type_lecon,
            contenu=contenu,
            video_url=video_url,
            ordre=ordre
        )
        messages.success(request, f'✅ Leçon "{titre}" ajoutée !')
        return redirect('courses:course_detail', slug=cours.slug)
    
    return render(request, 'courses/lecon_form.html', {'cours': cours})

@login_required
@teacher_required
def publier_cours(request, cours_id):
    """Publier un cours (enseignant)"""
    cours = get_object_or_404(Cours, id=cours_id, instructeur=request.user)
    cours.est_publie = True
    cours.save()
    envoyer_email_cours_publie(cours, request.user)
    messages.success(request, f'✅ Cours "{cours.titre}" publié !')
    return redirect('courses:course_detail', slug=cours.slug)

# ========== QUIZ ==========

@login_required
def quiz_detail(request, lecon_id):
    """Afficher un quiz"""
    lecon = get_object_or_404(Lecon, id=lecon_id)
    try:
        quiz = Quiz.objects.get(lecon=lecon)
    except Quiz.DoesNotExist:
        messages.error(request, "❌ Cette leçon n'a pas de quiz.")
        return redirect('courses:course_detail', slug=lecon.cours.slug)
    
    tentative_existante = TentativeQuiz.objects.filter(
        apprenant=request.user, quiz=quiz
    ).first()
    questions = quiz.questions.all().order_by('ordre')
    
    return render(request, 'courses/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions,
        'tentative_existante': tentative_existante,
    })

@login_required
def submit_quiz(request, quiz_id):
    """Soumettre les réponses d'un quiz"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    
    if request.method == 'POST':
        score = 0
        total_points = 0
        
        for question in quiz.questions.all():
            total_points += question.points
            reponse_id = request.POST.get(f'question_{question.id}')
            if reponse_id:
                try:
                    reponse = Reponse.objects.get(id=reponse_id)
                    if reponse.est_correcte:
                        score += question.points
                except Reponse.DoesNotExist:
                    pass
        
        score_pourcentage = int((score / total_points) * 100) if total_points > 0 else 0
        est_reussi = score_pourcentage >= quiz.score_pour_reussite
        
        tentative = TentativeQuiz.objects.create(
            apprenant=request.user,
            quiz=quiz,
            score=score_pourcentage,
            total_points=total_points,
            est_reussi=est_reussi
        )
        messages.success(request, f'✅ Quiz terminé ! Score : {score_pourcentage}% {"🎉 Réussi !" if est_reussi else "❌ Réessayez !"}')
        return redirect('courses:quiz_resultat', tentative_id=tentative.id)
    
    return redirect('courses:quiz_detail', lecon_id=quiz.lecon.id)

@login_required
def quiz_resultat(request, tentative_id):
    """Afficher le résultat d'un quiz"""
    tentative = get_object_or_404(TentativeQuiz, id=tentative_id, apprenant=request.user)
    return render(request, 'courses/quiz_resultat.html', {'tentative': tentative, 'quiz': tentative.quiz})

@login_required
def quiz_history(request):
    """Historique des quiz passés"""
    tentatives = TentativeQuiz.objects.filter(apprenant=request.user).order_by('-date_tentative')
    return render(request, 'courses/quiz_history.html', {'tentatives': tentatives})

# ========== CRÉATION DE QUIZ POUR ENSEIGNANTS ==========

@login_required
@teacher_required
def quiz_create(request):
    """Créer un quiz pour une leçon (enseignant)"""
    if request.method == 'POST':
        lecon_id = request.POST.get('lecon')
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        score = request.POST.get('score', 70)
        
        lecon = get_object_or_404(Lecon, id=lecon_id)
        
        if lecon.cours.instructeur != request.user:
            messages.error(request, "❌ Vous n'êtes pas autorisé à créer un quiz pour ce cours.")
            return redirect('courses:my_courses')
        
        quiz = Quiz.objects.create(
            lecon=lecon,
            titre=titre,
            description=description,
            score_pour_reussite=score
        )
        messages.success(request, f"✅ Quiz '{titre}' créé ! Ajoutez maintenant des questions.")
        return redirect('courses:quiz_edit', quiz_id=quiz.id)
    
    lecons = Lecon.objects.filter(cours__instructeur=request.user)
    return render(request, 'courses/quiz_create.html', {'lecons': lecons})

@login_required
@teacher_required
def quiz_edit(request, quiz_id):
    """Modifier un quiz et ajouter des questions (enseignant)"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    
    if quiz.lecon.cours.instructeur != request.user:
        messages.error(request, "❌ Vous n'êtes pas autorisé à modifier ce quiz.")
        return redirect('courses:my_courses')
    
    if request.method == 'POST':
        question_text = request.POST.get('question_text')
        question_type = request.POST.get('question_type', 'choix_unique')
        points = request.POST.get('points', 1)
        
        if question_text:
            question = Question.objects.create(
                quiz=quiz,
                question=question_text,
                type=question_type,
                points=points
            )
            reponses = request.POST.getlist('reponses[]')
            correctes = request.POST.getlist('correctes[]')
            
            for i, texte in enumerate(reponses):
                if texte.strip():
                    est_correcte = str(i) in correctes
                    Reponse.objects.create(
                        question=question,
                        texte=texte.strip(),
                        est_correcte=est_correcte
                    )
            messages.success(request, "✅ Question ajoutée !")
            return redirect('courses:quiz_edit', quiz_id=quiz.id)
    
    questions = quiz.questions.all().order_by('ordre')
    return render(request, 'courses/quiz_edit.html', {
        'quiz': quiz,
        'questions': questions
    })

@login_required
@teacher_required
def quiz_delete(request, quiz_id):
    """Supprimer un quiz (enseignant)"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    if quiz.lecon.cours.instructeur == request.user:
        quiz.delete()
        messages.success(request, "✅ Quiz supprimé !")
    else:
        messages.error(request, "❌ Vous n'êtes pas autorisé.")
    return redirect('courses:my_courses')

# ========== CERTIFICAT ==========

@login_required
def generer_certificat(request, cours_id):
    """Générer un certificat PDF pour un cours terminé"""
    cours = get_object_or_404(Cours, id=cours_id)
    lecons = cours.lecons.all()
    
    for lecon in lecons:
        progression = Progression.objects.filter(apprenant=request.user, lecon=lecon).first()
        if not progression or progression.statut != 'termine':
            messages.error(request, "❌ Vous devez terminer toutes les leçons pour obtenir le certificat.")
            return redirect('courses:course_detail', slug=cours.slug)
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    p.setFillColor(colors.white)
    p.rect(0, 0, width, height, fill=1, stroke=0)
    p.setStrokeColor(colors.gold)
    p.setLineWidth(2)
    p.rect(20, 20, width-40, height-40, stroke=1, fill=0)
    
    p.setFont("Helvetica-Bold", 40)
    p.setFillColor(colors.gold)
    p.drawCentredString(width/2, height-100, "🏆 CERTIFICAT")
    p.setFont("Helvetica", 20)
    p.setFillColor(colors.black)
    p.drawCentredString(width/2, height-150, "DE RÉUSSITE")
    
    p.setFont("Helvetica-Bold", 28)
    p.setFillColor(colors.navy)
    p.drawCentredString(width/2, height-230, request.user.get_full_name() or request.user.username)
    
    p.setFont("Helvetica", 16)
    p.setFillColor(colors.black)
    p.drawCentredString(width/2, height-290, "a terminé avec succès le cours :")
    p.setFont("Helvetica-Bold", 22)
    p.setFillColor(colors.navy)
    p.drawCentredString(width/2, height-340, cours.titre)
    
    p.setFont("Helvetica", 12)
    p.setFillColor(colors.gray)
    p.drawCentredString(width/2, height-390, "Ce certificat atteste de la réussite du cours")
    p.drawCentredString(width/2, height-410, "et valide les compétences acquises.")
    
    date_str = datetime.now().strftime("%d %B %Y")
    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)
    p.drawCentredString(width/2, 120, f"Délivré le {date_str}")
    
    p.setStrokeColor(colors.black)
    p.setLineWidth(1)
    p.line(width/2 - 100, 80, width/2 + 100, 80)
    p.setFont("Helvetica", 10)
    p.drawCentredString(width/2, 65, "Signature de l'instructeur")
    
    p.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=certificat_{cours.slug}.pdf'
    
    envoyer_email_certificat(request.user, cours)
    messages.success(request, f"🎓 Certificat généré pour '{cours.titre}' !")
    return response

# ========== FORUM ==========

def forum_home(request):
    """Page d'accueil du forum : liste tous les cours avec des sujets"""
    cours_avec_forum = Cours.objects.filter(
        topics__isnull=False
    ).distinct().order_by('-created_at')
    
    return render(request, 'courses/forum_home.html', {
        'cours_avec_forum': cours_avec_forum
    })

@login_required
def forum_list(request, cours_id):
    """Liste des sujets du forum pour un cours"""
    cours = get_object_or_404(Cours, id=cours_id)
    topics = ForumTopic.objects.filter(cours=cours)
    return render(request, 'courses/forum_list.html', {
        'cours': cours,
        'topics': topics
    })

@login_required
def forum_topic_create(request, cours_id):
    """Créer un nouveau sujet"""
    cours = get_object_or_404(Cours, id=cours_id)
    
    if request.method == 'POST':
        titre = request.POST.get('titre')
        contenu = request.POST.get('contenu')
        
        topic = ForumTopic.objects.create(
            cours=cours,
            auteur=request.user,
            titre=titre,
            contenu=contenu
        )
        messages.success(request, "✅ Sujet créé !")
        return redirect('courses:forum_topic_detail', topic_id=topic.id)
    
    return render(request, 'courses/forum_topic_create.html', {'cours': cours})

@login_required
def forum_topic_detail(request, topic_id):
    """Voir un sujet et ses réponses"""
    topic = get_object_or_404(ForumTopic, id=topic_id)
    
    if request.method == 'POST':
        contenu = request.POST.get('contenu')
        if contenu:
            ForumComment.objects.create(
                topic=topic,
                auteur=request.user,
                contenu=contenu
            )
            messages.success(request, "✅ Réponse ajoutée !")
            return redirect('courses:forum_topic_detail', topic_id=topic.id)
    
    return render(request, 'courses/forum_topic_detail.html', {'topic': topic})

# ========== ÉVALUATION DES COURS ==========

@login_required
def evaluer_cours(request, cours_id):
    """Évaluer un cours"""
    cours = get_object_or_404(Cours, id=cours_id)
    
    if request.method == 'POST':
        note = request.POST.get('note')
        commentaire = request.POST.get('commentaire', '')
        
        if EvaluationCours.objects.filter(cours=cours, etudiant=request.user).exists():
            messages.error(request, "❌ Vous avez déjà évalué ce cours.")
            return redirect('courses:course_detail', slug=cours.slug)
        
        EvaluationCours.objects.create(
            cours=cours,
            etudiant=request.user,
            note=note,
            commentaire=commentaire
        )
        messages.success(request, "✅ Merci pour votre évaluation !")
        return redirect('courses:course_detail', slug=cours.slug)
    
    return redirect('courses:course_detail', slug=cours.slug)

# ========== STATISTIQUES ENSEIGNANT ==========

@login_required
@teacher_required
def teacher_stats(request):
    """Statistiques pour un enseignant"""
    cours = Cours.objects.filter(instructeur=request.user)
    total_etudiants = 0
    total_quiz_tentes = 0
    total_tentatives = 0
    total_reussis = 0
    
    for c in cours:
        etudiants = Progression.objects.filter(lecon__cours=c).values('apprenant').distinct().count()
        total_etudiants += etudiants
        
        for lecon in c.lecons.all():
            if hasattr(lecon, 'quiz'):
                tentatives = TentativeQuiz.objects.filter(quiz=lecon.quiz)
                total_tentatives += tentatives.count()
                total_reussis += tentatives.filter(est_reussi=True).count()
    
    taux_reussite = round((total_reussis / total_tentatives * 100), 2) if total_tentatives > 0 else 0
    
    context = {
        'cours': cours,
        'total_etudiants': total_etudiants,
        'total_quiz_tentes': total_tentatives,
        'taux_reussite': taux_reussite,
        'nb_cours': cours.count(),
    }
    return render(request, 'courses/teacher_stats.html', context)

# ========== ADMIN DASHBOARD ==========

@login_required
@admin_required
def admin_dashboard(request):
    """Tableau de bord administrateur avec statistiques et graphiques"""
    today = datetime.now().date()
    
    total_users = User.objects.count()
    total_enseignants = User.objects.filter(profile__role='enseignant').count()
    total_etudiants = User.objects.filter(profile__role='etudiant').count()
    total_cours = Cours.objects.count()
    total_lecons = Lecon.objects.count()
    total_quiz = Quiz.objects.count()
    
    total_tentatives = TentativeQuiz.objects.count()
    tentatives_reussies = TentativeQuiz.objects.filter(est_reussi=True).count()
    taux_reussite = round((tentatives_reussies / total_tentatives * 100), 2) if total_tentatives > 0 else 0
    
    abonnements_actifs = User.objects.filter(profile__abonnement_actif=True).count()
    paiements_recents = Paiement.objects.filter(statut='valide').order_by('-date_paiement')[:5]
    dernieres_inscriptions = User.objects.order_by('-date_joined')[:5]
    derniers_cours = Cours.objects.order_by('-created_at')[:5]

    # Données graphiques
    dates_7_jours = []
    inscriptions_7_jours = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        dates_7_jours.append(date.strftime('%d/%m'))
        count = User.objects.filter(date_joined__date=date).count()
        inscriptions_7_jours.append(count)
    
    categories = Categorie.objects.annotate(nb_cours=Count('cours'))
    categories_labels = [c.nom for c in categories]
    categories_data = [c.nb_cours for c in categories]
    if not categories_labels:
        categories_labels = ['Aucune catégorie']
        categories_data = [0]

    quiz_reussis = TentativeQuiz.objects.filter(est_reussi=True).count()
    quiz_echoues = TentativeQuiz.objects.filter(est_reussi=False).count()
    
    paiements_7_jours = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        stripe_count = Paiement.objects.filter(
            statut='valide',
            date_paiement__date=date
        ).count()
        mobile_count = TransactionMobileMoney.objects.filter(
            statut='confirme',
            date_confirmation__date=date
        ).count()
        paiements_7_jours.append(stripe_count + mobile_count)

    context = {
        'total_users': total_users,
        'total_enseignants': total_enseignants,
        'total_etudiants': total_etudiants,
        'total_cours': total_cours,
        'total_lecons': total_lecons,
        'total_quiz': total_quiz,
        'taux_reussite': taux_reussite,
        'abonnements_actifs': abonnements_actifs,
        'paiements_recents': paiements_recents,
        'dernieres_inscriptions': dernieres_inscriptions,
        'derniers_cours': derniers_cours,
        'dates_7_jours': json.dumps(dates_7_jours),
        'inscriptions_7_jours': json.dumps(inscriptions_7_jours),
        'categories_labels': json.dumps(categories_labels),
        'categories_data': json.dumps(categories_data),
        'quiz_reussis': quiz_reussis,
        'quiz_echoues': quiz_echoues,
        'paiements_7_jours': json.dumps(paiements_7_jours),
    }
    return render(request, 'admin/dashboard.html', context)

# ========== EXPORT DES DONNÉES ==========

@login_required
def export_data(request, format_type, data_type):
    """
    Exporter les données en PDF ou Excel
    format_type : 'pdf' ou 'excel'
    data_type : 'quiz' ou 'etudiants'
    """
    user = request.user
    
    if data_type == 'quiz':
        if not (user.is_superuser or user.profile.role == 'enseignant'):
            messages.error(request, "❌ Accès non autorisé.")
            return redirect('core:dashboard')
    
    if data_type == 'quiz':
        if user.is_superuser:
            quiz_list = Quiz.objects.all()
        else:
            quiz_list = Quiz.objects.filter(lecon__cours__instructeur=user)
        
        data_rows = []
        headers = ['Quiz', 'Leçon', 'Cours', 'Étudiant', 'Score (%)', 'Résultat', 'Date']
        for quiz in quiz_list:
            for tentative in quiz.tentatives.all():
                data_rows.append([
                    quiz.titre,
                    quiz.lecon.titre,
                    quiz.lecon.cours.titre,
                    tentative.apprenant.username,
                    tentative.score,
                    '✅ Réussi' if tentative.est_reussi else '❌ Échoué',
                    tentative.date_tentative.strftime('%d/%m/%Y %H:%M')
                ])
        title = "Résultats des quiz"
    
    elif data_type == 'etudiants':
        etudiants = User.objects.filter(profile__role='etudiant')
        data_rows = []
        headers = ['Nom d\'utilisateur', 'Email', 'Prénom', 'Nom', 'Téléphone', 'Niveau', 'Abonnement actif']
        for etudiant in etudiants:
            data_rows.append([
                etudiant.username,
                etudiant.email,
                etudiant.first_name or '',
                etudiant.last_name or '',
                etudiant.profile.phone or '',
                etudiant.profile.niveau_etude or '',
                '✅ Oui' if etudiant.profile.abonnement_actif else '❌ Non'
            ])
        title = "Liste des étudiants"
    
    else:
        messages.error(request, "❌ Type de données invalide.")
        return redirect('core:dashboard')
    
    if format_type == 'excel':
        wb = Workbook()
        ws = wb.active
        ws.title = data_type.capitalize()
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        for row_idx, row_data in enumerate(data_rows, 2):
            for col_idx, value in enumerate(row_data, 1):
                ws.cell(row=row_idx, column=col_idx, value=value)
        
        for col in range(1, len(headers) + 1):
            column_letter = ws.cell(row=1, column=col).column_letter
            max_length = 0
            for row in range(1, len(data_rows) + 2):
                cell_value = ws.cell(row=row, column=col).value
                if cell_value:
                    max_length = max(max_length, len(str(cell_value)))
            ws.column_dimensions[column_letter].width = min(max_length + 4, 30)
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        filename = f"{data_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        response['Content-Disposition'] = f'attachment; filename={filename}'
        wb.save(response)
        return response
    
    elif format_type == 'pdf':
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#4F46E5'),
            alignment=1,
            spaceAfter=20
        )
        normal_style = styles['Normal']
        
        elements.append(Paragraph(f"{title}", title_style))
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", normal_style))
        elements.append(Spacer(1, 0.5*cm))
        
        table_data = [headers] + data_rows
        table = Table(table_data, repeatRows=1)
        
        table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F46E5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ])
        table.setStyle(table_style)
        elements.append(table)
        
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer, content_type='application/pdf')
        filename = f"{data_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        response['Content-Disposition'] = f'attachment; filename={filename}'
        return response
    
    else:
        messages.error(request, "❌ Format invalide.")
        return redirect('core:dashboard')