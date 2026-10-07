from django.core.management.base import BaseCommand
from courses.notifications import envoyer_rappels_automatiques

class Command(BaseCommand):
    help = 'Envoyer des rappels par email aux utilisateurs qui ont des cours en cours'

    def handle(self, *args, **options):
        self.stdout.write('📧 Envoi des rappels...')
        envoye = envoyer_rappels_automatiques()
        self.stdout.write(self.style.SUCCESS(f'✅ {envoye} rappels envoyés'))