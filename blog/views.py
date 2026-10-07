from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from .models import Article, Categorie

def liste_articles(request):
    """Liste des articles publiés avec pagination"""
    articles = Article.objects.filter(statut='publie').select_related('auteur', 'categorie')
    paginator = Paginator(articles, 6)  # 6 articles par page
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)

    categories = Categorie.objects.all()

    context = {
        'articles': articles_page,
        'categories': categories,
    }
    return render(request, 'blog/liste.html', context)

def detail_article(request, slug):
    """Page de détail d'un article"""
    article = get_object_or_404(Article, slug=slug, statut='publie')
    # Récupérer les articles similaires (même catégorie)
    articles_similaires = Article.objects.filter(
        categorie=article.categorie,
        statut='publie'
    ).exclude(id=article.id)[:3]

    context = {
        'article': article,
        'articles_similaires': articles_similaires,
    }
    return render(request, 'blog/detail.html', context)

@staff_member_required
def creer_article(request):
    """Vue simplifiée pour créer un article (staff uniquement)"""
    # À développer si besoin
    pass

# blog/views.py (version complète)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Article, Categorie, Commentaire
from .forms import CommentaireForm

def liste_articles(request):
    articles = Article.objects.filter(statut='publie').select_related('auteur', 'categorie')
    paginator = Paginator(articles, 6)
    page = request.GET.get('page')
    articles_page = paginator.get_page(page)
    categories = Categorie.objects.all()
    context = {
        'articles': articles_page,
        'categories': categories,
    }
    return render(request, 'blog/liste.html', context)

def detail_article(request, slug):
    article = get_object_or_404(Article, slug=slug, statut='publie')

    # Récupérer les commentaires approuvés
    commentaires = article.commentaires.filter(approuve=True)

    # Formulaire de commentaire
    if request.method == 'POST':
        form = CommentaireForm(request.POST, user=request.user if request.user.is_authenticated else None)
        if form.is_valid():
            commentaire = form.save(commit=False)
            commentaire.article = article
            if request.user.is_authenticated:
                commentaire.auteur = request.user
                commentaire.pseudo = request.user.username  # ou laisser vide
                commentaire.approuve = True  # Auto-approuvé pour les connectés (optionnel)
            else:
                commentaire.approuve = False  # À modérer
            commentaire.save()
            messages.success(request, "✅ Votre commentaire a été envoyé ! (en attente de validation)")
            return redirect('blog:detail', slug=article.slug)
    else:
        form = CommentaireForm(user=request.user if request.user.is_authenticated else None)

    articles_similaires = Article.objects.filter(
        categorie=article.categorie,
        statut='publie'
    ).exclude(id=article.id)[:3]

    context = {
        'article': article,
        'commentaires': commentaires,
        'form': form,
        'articles_similaires': articles_similaires,
    }
    return render(request, 'blog/detail.html', context)