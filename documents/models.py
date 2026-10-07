import os
from django.db import models
from django.contrib.auth import get_user_model
from courses.models import Cours

User = get_user_model()

class Document(models.Model):
    TYPE_CHOICES = (
        ('pdf', 'PDF'),
        ('docx', 'Word'),
        ('txt', 'Texte'),
    )

    titre = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    fichier = models.FileField(upload_to='documents/%Y/%m/%d/')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, blank=True)
    cours = models.ForeignKey(Cours, on_delete=models.SET_NULL, null=True, blank=True, related_name='documents')
    contenu_extrait = models.TextField(blank=True, help_text="Texte extrait du fichier")
     # ⬇️ AJOUTE CETTE LIGNE
    mots_cles = models.TextField(blank=True, help_text="Mots-clés extraits pour la recherche")
    date_import = models.DateTimeField(auto_now_add=True)
    importe_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-date_import']

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.type and self.fichier:
            ext = os.path.splitext(self.fichier.name)[1].lower()
            if ext == '.pdf':
                self.type = 'pdf'
            elif ext == '.docx':
                self.type = 'docx'
            elif ext == '.txt':
                self.type = 'txt'
        if self.fichier and not self.contenu_extrait:
            self.contenu_extrait = self.extraire_texte()
        super().save(*args, **kwargs)

    def extraire_texte(self):
        try:
            if self.type == 'pdf':
                return self._extraire_pdf()
            elif self.type == 'docx':
                return self._extraire_docx()
            elif self.type == 'txt':
                return self._extraire_txt()
        except Exception as e:
            return f"Erreur d'extraction : {str(e)}"
        return ""

    def _extraire_pdf(self):
        from PyPDF2 import PdfReader
        reader = PdfReader(self.fichier.path)
        return "\n".join([page.extract_text() or "" for page in reader.pages]).strip()

    def _extraire_docx(self):
        from docx import Document as DocxDocument
        doc = DocxDocument(self.fichier.path)
        return "\n".join([p.text for p in doc.paragraphs]).strip()

    def _extraire_txt(self):
        with open(self.fichier.path, 'r', encoding='utf-8') as f:
            return f.read().strip()
            