from django.contrib import admin
from .models import Categorie, Cours, Lecon, Progression, Quiz, Question, Reponse, TentativeQuiz

class ReponseInline(admin.TabularInline):
    model = Reponse
    extra = 4
    fields = ['texte', 'est_correcte']

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 3
    fields = ['question', 'type', 'ordre', 'points']
    inlines = [ReponseInline]

class QuizAdmin(admin.ModelAdmin):
    list_display = ['titre', 'lecon', 'score_pour_reussite', 'duree_minutes']
    search_fields = ['titre', 'lecon__titre']
    inlines = [QuestionInline]

class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question', 'quiz', 'type', 'points']
    inlines = [ReponseInline]

class ReponseAdmin(admin.ModelAdmin):
    list_display = ['texte', 'question', 'est_correcte']

admin.site.register(Categorie)
admin.site.register(Cours)
admin.site.register(Lecon)
admin.site.register(Progression)
admin.site.register(Quiz, QuizAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Reponse, ReponseAdmin)
admin.site.register(TentativeQuiz)