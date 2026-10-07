from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # ---- Gestion des cours ----
    path('mes-cours/', views.my_courses, name='my_courses'),
    path('creer/', views.course_create, name='course_create'),
    path('recommendations/', views.recommendations, name='recommendations'),
    path('<int:cours_id>/ajouter-lecon/', views.add_lecon, name='add_lecon'),
    
    # ---- Forum (DOIT ÊTRE AVANT <slug:slug>) ----
    path('forum/', views.forum_home, name='forum_home'),
    path('forum/<int:cours_id>/', views.forum_list, name='forum_list'),
    path('forum/topic/creer/<int:cours_id>/', views.forum_topic_create, name='forum_topic_create'),
    path('forum/topic/<int:topic_id>/', views.forum_topic_detail, name='forum_topic_detail'),
    
    # ---- Quiz (étudiants) ----
    path('quiz/<int:lecon_id>/', views.quiz_detail, name='quiz_detail'),
    path('quiz/submit/<int:quiz_id>/', views.submit_quiz, name='submit_quiz'),
    path('quiz/resultat/<int:tentative_id>/', views.quiz_resultat, name='quiz_resultat'),
    path('quiz/historique/', views.quiz_history, name='quiz_history'),
    
    # ---- Création de quiz (enseignants) ----
    path('quiz/creer/', views.quiz_create, name='quiz_create'),           # 👈 AJOUT
    path('quiz/editer/<int:quiz_id>/', views.quiz_edit, name='quiz_edit'), # 👈 AJOUT
    path('quiz/supprimer/<int:quiz_id>/', views.quiz_delete, name='quiz_delete'), # 👈 AJOUT
    
    # ---- Certificat ----
    path('certificat/<int:cours_id>/', views.generer_certificat, name='generer_certificat'),
    
    # ---- Évaluation ----
    path('evaluer/<int:cours_id>/', views.evaluer_cours, name='evaluer_cours'),
    
    # ---- Statistiques enseignant ----
    path('teacher/stats/', views.teacher_stats, name='teacher_stats'),
    
    # ---- Admin Dashboard ----
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # ---- Export des données ----
    path('export/<str:format_type>/<str:data_type>/', views.export_data, name='export_data'),
    
    # ---- Chat ----
    path('chat/', views.chat_list, name='chat_list'),
    path('chat/<int:room_id>/', views.chat_detail, name='chat_detail'),
    path('chat/start/<int:user_id>/', views.chat_start, name='chat_start'),
    path('chat/send/<int:room_id>/', views.chat_send, name='chat_send'),
    path('chat/api/<int:room_id>/', views.chat_messages_api, name='chat_messages_api'),
    
    # ---- Détail d'un cours (DOIT ÊTRE EN DERNIER !) ----
    path('<slug:slug>/', views.course_detail, name='course_detail'),
    
    # ---- Liste des cours (EN DERNIER) ----
    path('', views.course_list, name='course_list'),
]