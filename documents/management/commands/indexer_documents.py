from django.core.management.base import BaseCommand
from documents.models import Document
from documents.utils import indexer_document

class Command(BaseCommand):
    help = 'Indexe tous les documents non encore indexés'

    def handle(self, *args, **options):
        docs = Document.objects.filter(traite=False)
        self.stdout.write(f"Indexation de {docs.count()} documents...")
        for doc in docs:
            nb = indexer_document(doc.pk)
            self.stdout.write(f" - {doc.titre}: {nb} extraits")
        self.stdout.write("✅ Terminé.")