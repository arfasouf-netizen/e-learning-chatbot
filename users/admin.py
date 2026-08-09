from django.contrib import admin
from .models import Profile

admin.site.register(Profile)

from .models import TransactionMobileMoney

@admin.register(TransactionMobileMoney)
class TransactionMobileMoneyAdmin(admin.ModelAdmin):
    list_display = ['reference', 'user', 'abonnement', 'montant', 'telephone', 'statut', 'date_creation']
    list_filter = ['statut', 'operateur']
    search_fields = ['reference', 'telephone']
    actions = ['confirmer_paiement']
    
    def confirmer_paiement(self, request, queryset):
        from datetime import datetime, timedelta
        for transaction in queryset:
            if transaction.statut == 'en_attente':
                transaction.statut = 'confirme'
                transaction.date_confirmation = datetime.now()
                transaction.save()
                
                # Activer l'abonnement
                profile = transaction.user.profile
                profile.abonnement_actif = True
                profile.abonnement_date = datetime.now()
                profile.abonnement_fin = datetime.now() + timedelta(days=transaction.abonnement.duree_jours)
                profile.save()
        self.message_user(request, f"✅ {queryset.count()} paiement(s) confirmé(s).")
    confirmer_paiement.short_description = "Confirmer les paiements sélectionnés"