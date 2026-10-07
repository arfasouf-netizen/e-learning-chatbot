from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Q
from .models import Document
from .forms import DocumentImportForm

@staff_member_required
def importer_document(request):
    """
    Vue pour importer un document (admin uniquement)
    """
    if request.method == 'POST':
        form = DocumentImportForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.importe_par = request.user
            doc.save()
            messages.success(request, f"✅ Document '{doc.titre}' importé avec succès.")
            return redirect('documents:liste')
    else:
        form = DocumentImportForm()
    return render(request, 'documents/importer.html', {'form': form})

@staff_member_required
def liste_documents(request):
    """
    Liste des documents avec recherche et filtres
    """
    # Récupérer les paramètres de recherche
    query = request.GET.get('q', '').strip()
    type_filtre = request.GET.get('type', '')

    # Requête de base
    documents = Document.objects.all()

    # Appliquer la recherche par mot-clé
    if query:
        # Nettoyer la requête : enlever les espaces multiples, split en mots-clés
        mots_cles = [mot.strip() for mot in query.split() if mot.strip()]
        
        # Construire une requête Q pour chaque mot-clé
        q_filters = Q()
        for mot in mots_cles:
            q_filters |= (
                Q(titre__icontains=mot) |
                Q(description__icontains=mot) |
                Q(contenu_extrait__icontains=mot)
            )
        
        if q_filters:
            documents = documents.filter(q_filters)

    # Appliquer le filtre par type
    if type_filtre:
        documents = documents.filter(type=type_filtre)

    # Récupérer les types disponibles pour le filtre
    types_disponibles = Document.objects.values_list('type', flat=True).distinct().exclude(type='')

    context = {
        'documents': documents,
        'query': query,
        'type_filtre': type_filtre,
        'types_disponibles': types_disponibles,
    }
    return render(request, 'documents/liste.html', context)

@staff_member_required
def detail_document(request, pk):
    """
    Détail d'un document avec son texte extrait
    """
    doc = get_object_or_404(Document, pk=pk)
    return render(request, 'documents/detail.html', {'document': doc})

@staff_member_required
def search_documents(request):
    """
    Vue de recherche dédiée (redirige vers liste avec paramètres)
    """
    query = request.GET.get('q', '').strip()
    if query:
        return redirect(f'/documents/?q={query}')
    return redirect('documents:liste')