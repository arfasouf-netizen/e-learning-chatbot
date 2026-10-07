from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.text import slugify

User = get_user_model()

class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

class Article(models.Model):
    STATUTS = (
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
    )

    titre = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    contenu = models.TextField()
    image = models.ImageField(upload_to='blog/', blank=True, null=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles')
    statut = models.CharField(max_length=10, choices=STATUTS, default='brouillon')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_publication = models.DateTimeField(null=True, blank=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_publication', '-date_creation']

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        if self.statut == 'publie' and not self.date_publication:
            self.date_publication = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('blog:detail', kwargs={'slug': self.slug})
        # blog/models.py (ajout)

class Commentaire(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='commentaires')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    pseudo = models.CharField(max_length=100, blank=True, help_text="Si non connecté, laissez un pseudo")
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    approuve = models.BooleanField(default=False, help_text="Cocher pour valider le commentaire")

    class Meta:
        ordering = ['date_creation']

    def __str__(self):
        return f"Commentaire de {self.auteur.username if self.auteur else self.pseudo}"

    def get_gravatar(self, size=80):
        """Retourne l'URL de l'avatar Gravatar (si l'utilisateur a un compte)"""
        if self.auteur and self.auteur.email:
            import hashlib
            email = self.auteur.email.lower().strip()
            hash = hashlib.md5(email.encode()).hexdigest()
            return f"https://www.gravatar.com/avatar/{hash}?s={size}&d=mp"
        return f"https://www.gravatar.com/avatar/00000000000000000000000000000000?s={size}&d=mp"