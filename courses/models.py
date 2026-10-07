from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True, blank=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nom

class Cours(models.Model):
    NIVEAUX = [
        ('debutant', 'Débutant'),
        ('intermediaire', 'Intermédiaire'),
        ('avance', 'Avancé'),
    ]
    
    titre = models.CharField(max_length=200)
    description = models.TextField()
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True)
    niveau = models.CharField(max_length=20, choices=NIVEAUX, default='debutant')
    slug = models.SlugField(unique=True, blank=True)
    instructeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cours_crees')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    est_publie = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.titre

class Lecon(models.Model):
    TYPES = [
        ('video', 'Vidéo'),
        ('pdf', 'PDF'),
        ('texte', 'Texte'),
        ('fichier', 'Fichier'),
    ]
    
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='lecons')
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    type = models.CharField(max_length=20, choices=TYPES, default='texte')
    contenu = models.TextField(blank=True)
    video_url = models.URLField(blank=True, null=True)
    fichier = models.FileField(upload_to='lecons/', blank=True, null=True)
    fichier_nom = models.CharField(max_length=255, blank=True, null=True)
    ordre = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['ordre']
    
    def __str__(self):
        return f"{self.cours.titre} - {self.titre}"

class Progression(models.Model):
    STATUTS = [
        ('pas_commence', 'Pas commencé'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
    ]
    
    apprenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progressions')
    lecon = models.ForeignKey(Lecon, on_delete=models.CASCADE, related_name='progressions')
    statut = models.CharField(max_length=20, choices=STATUTS, default='pas_commence')
    temps_passe = models.IntegerField(default=0)
    derniere_visite = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['apprenant', 'lecon']
    
    def __str__(self):
        return f"{self.apprenant.username} - {self.lecon.titre}"

class Quiz(models.Model):
    lecon = models.OneToOneField(Lecon, on_delete=models.CASCADE, related_name='quiz')
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    score_pour_reussite = models.IntegerField(default=70)
    duree_minutes = models.IntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Quiz: {self.titre}"

class Question(models.Model):
    TYPES = [
        ('choix_unique', 'Choix unique'),
        ('choix_multiple', 'Choix multiple'),
        ('vrai_faux', 'Vrai/Faux'),
    ]
    
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question = models.TextField()
    type = models.CharField(max_length=20, choices=TYPES, default='choix_unique')
    ordre = models.IntegerField(default=0)
    points = models.IntegerField(default=1)
    
    class Meta:
        ordering = ['ordre']
    
    def __str__(self):
        return self.question[:50]

class Reponse(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='reponses')
    texte = models.CharField(max_length=255)
    est_correcte = models.BooleanField(default=False)
    
    def __str__(self):
        return self.texte[:30]

class TentativeQuiz(models.Model):
    apprenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tentatives_quiz')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='tentatives')
    score = models.IntegerField(default=0)
    total_points = models.IntegerField(default=0)
    est_reussi = models.BooleanField(default=False)
    date_tentative = models.DateTimeField(auto_now_add=True)
    temps_passe = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-date_tentative']
    
    def __str__(self):
        return f"{self.apprenant.username} - {self.quiz.titre} - {self.score}%"

class ForumTopic(models.Model):
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='topics')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    est_epingle = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-est_epingle', '-created_at']
    
    def __str__(self):
        return self.titre
    
    def nb_reponses(self):
        return self.comments.count()

class ForumComment(models.Model):
    topic = models.ForeignKey(ForumTopic, on_delete=models.CASCADE, related_name='comments')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    contenu = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Commentaire de {self.auteur.username}"

class EvaluationCours(models.Model):
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='evaluations')
    etudiant = models.ForeignKey(User, on_delete=models.CASCADE)
    note = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=5)
    commentaire = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['cours', 'etudiant']
    
    def __str__(self):
        return f"{self.etudiant.username} - {self.cours.titre} : {self.note}/5"

class ChatRoom(models.Model):
    participants = models.ManyToManyField(User, related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Chat {self.id} - {self.participants.count()} participants"
    
    def get_other_participant(self, user):
        return self.participants.exclude(id=user.id).first()

class ChatMessage(models.Model):
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:30]}"