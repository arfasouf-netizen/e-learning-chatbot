from django.contrib import admin
from .models import FAQ, FeedbackChatbot

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question_courte', 'reponse_courte', 'actif', 'date_creation')
    list_filter = ('actif', 'date_creation')
    search_fields = ('question', 'reponse')
    actions = ['activer_faq', 'desactiver_faq']
    fields = ('question', 'reponse', 'actif', 'auteur')
    readonly_fields = ('date_creation', 'date_modification')

    def question_courte(self, obj):
        return obj.question[:60] + '...' if len(obj.question) > 60 else obj.question
    question_courte.short_description = "Question"

    def reponse_courte(self, obj):
        return obj.reponse[:60] + '...' if len(obj.reponse) > 60 else obj.reponse
    reponse_courte.short_description = "Réponse"

    def activer_faq(self, request, queryset):
        queryset.update(actif=True)
    activer_faq.short_description = "Activer les FAQ sélectionnées"

    def desactiver_faq(self, request, queryset):
        queryset.update(actif=False)
    desactiver_faq.short_description = "Désactiver les FAQ sélectionnées"

    def save_model(self, request, obj, form, change):
        if not obj.auteur:
            obj.auteur = request.user
        super().save_model(request, obj, form, change)


@admin.register(FeedbackChatbot)
class FeedbackChatbotAdmin(admin.ModelAdmin):
    list_display = ('question_courte', 'reponse_courte', 'utilisateur', 'approuve', 'date_creation')
    list_filter = ('approuve', 'date_creation')
    search_fields = ('question', 'reponse_proposee')
    actions = ['approuver_feedback', 'rejeter_feedback']

    def question_courte(self, obj):
        return obj.question[:60] + '...' if len(obj.question) > 60 else obj.question
    question_courte.short_description = "Question"

    def reponse_courte(self, obj):
        return obj.reponse_proposee[:60] + '...' if len(obj.reponse_proposee) > 60 else obj.reponse_proposee
    reponse_courte.short_description = "Réponse proposée"

    def approuver_feedback(self, request, queryset):
        # Ajouter à la FAQ et marquer comme approuvé
        for feedback in queryset:
            if not feedback.approuve:
                FAQ.objects.create(
                    question=feedback.question,
                    reponse=feedback.reponse_proposee,
                    auteur=request.user
                )
                feedback.approuve = True
                feedback.save()
        self.message_user(request, f"{queryset.count()} feedback(s) approuvé(s) et ajouté(s) à la FAQ.")
    approuver_feedback.short_description = "Approuver et ajouter à la FAQ"

    def rejeter_feedback(self, request, queryset):
        queryset.delete()
        self.message_user(request, f"{queryset.count()} feedback(s) rejeté(s) et supprimé(s).")
    rejeter_feedback.short_description = "Rejeter et supprimer"