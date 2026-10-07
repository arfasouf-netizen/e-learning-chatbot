import json
import ollama
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from documents.models import Document
from .models import FAQ, FeedbackChatbot

# ===== CHARGEMENT DE LA FAQ (LAZY) =====
# On initialise à None, on chargera au premier appel
FAQ_LIST = None
VECTORIZER = None
TFIDF_MATRIX = None

def charger_faq():
    """Charge la FAQ depuis la base de données et prépare les vecteurs TF‑IDF"""
    global FAQ_LIST, VECTORIZER, TFIDF_MATRIX
    FAQ_LIST = list(FAQ.objects.filter(actif=True).values('question', 'reponse'))
    if FAQ_LIST:
        questions = [entry["question"] for entry in FAQ_LIST]
        VECTORIZER = TfidfVectorizer()
        TFIDF_MATRIX = VECTORIZER.fit_transform(questions)
    else:
        VECTORIZER = None
        TFIDF_MATRIX = None
    return FAQ_LIST

def trouver_reponse(message, user=None):
    """
    Recherche dans l'ordre :
    1. FAQ (TF‑IDF)
    2. Documents importés
    3. Ollama (IA locale)
    """
    global FAQ_LIST, VECTORIZER, TFIDF_MATRIX

    # Charger la FAQ au premier appel si nécessaire
    if FAQ_LIST is None:
        charger_faq()

    message = message.lower()

    # 1️⃣ RECHERCHE DANS LA FAQ (TF‑IDF)
    if TFIDF_MATRIX is not None and FAQ_LIST:
        user_vec = VECTORIZER.transform([message])
        similarities = cosine_similarity(user_vec, TFIDF_MATRIX).flatten()
        best_idx = np.argmax(similarities)
        if similarities[best_idx] > 0.25:
            return FAQ_LIST[best_idx]["reponse"]

    # 2️⃣ RECHERCHE DANS LES DOCUMENTS
    docs = Document.objects.all()
    if docs.exists():
        contenus = [doc.contenu_extrait for doc in docs if doc.contenu_extrait.strip()]
        if contenus:
            try:
                doc_vectorizer = TfidfVectorizer(max_features=1000, stop_words='french')
                doc_tfidf = doc_vectorizer.fit_transform(contenus)
                user_doc_vec = doc_vectorizer.transform([message])
                doc_sim = cosine_similarity(user_doc_vec, doc_tfidf).flatten()
                best_doc_idx = np.argmax(doc_sim)
                if doc_sim[best_doc_idx] > 0.1:
                    best_doc = docs[best_doc_idx]
                    contenu = best_doc.contenu_extrait
                    mots = message.split()
                    position = -1
                    for mot in mots:
                        pos = contenu.lower().find(mot)
                        if pos != -1:
                            position = pos
                            break
                    if position == -1:
                        position = 0
                    debut = max(0, position - 200)
                    fin = min(len(contenu), position + 200)
                    extrait = contenu[debut:fin]
                    return f"📄 D'après le document **{best_doc.titre}** :\n\n{extrait}..."
            except Exception:
                pass

    # 3️⃣ OLLAMA
    try:
        # Contexte des documents (optionnel)
        contexte = ""
        if docs.exists():
            docs_text = "\n".join([d.contenu_extrait[:2000] for d in docs if d.contenu_extrait])
            if docs_text:
                contexte = f"Voici des documents de référence :\n{docs_text}\n\n"

        response = ollama.chat(
            model='llama3.2:3b',  # ou 'mistral:7b'
            messages=[
                {"role": "system", "content": f"Tu es Arfa_educ, un assistant pédagogique. Réponds en français, de manière utile et encourageante.\n{contexte}"},
                {"role": "user", "content": message}
            ],
            options={"temperature": 0.7, "max_tokens": 400}
        )
        return response['message']['content'].strip()
    except Exception as e:
        return f"🤔 Je n'ai pas trouvé de réponse. (Erreur technique : {str(e)[:60]})"

@login_required
def chat(request):
    if 'chat_history' not in request.session:
        request.session['chat_history'] = []
    return render(request, 'chatbot/chat.html', {'messages': request.session['chat_history']})

@login_required
@csrf_exempt
def send_message(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        if not user_message:
            return JsonResponse({'error': 'Message vide'}, status=400)

        history = request.session.get('chat_history', [])
        reply = trouver_reponse(user_message, request.user)

        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": reply})
        if len(history) > 40:
            history = history[-40:]
        request.session['chat_history'] = history

        return JsonResponse({'reply': reply, 'status': 'success'})
    except Exception as e:
        return JsonResponse({'error': f'💥 Erreur : {str(e)}'}, status=500)

@login_required
@csrf_exempt
def feedback_message(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)
    try:
        data = json.loads(request.body)
        question = data.get('question', '').strip()
        reponse_proposee = data.get('reponse', '').strip()
        reponse_originale = data.get('original', '').strip()

        if not question or not reponse_proposee:
            return JsonResponse({'error': 'Données incomplètes'}, status=400)

        FeedbackChatbot.objects.create(
            question=question,
            reponse_proposee=reponse_proposee,
            reponse_originale=reponse_originale,
            utilisateur=request.user
        )
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@staff_member_required
def teach_bot(request):
    return render(request, 'chatbot/teach_bot.html')

@staff_member_required
def reset_history(request):
    if 'chat_history' in request.session:
        del request.session['chat_history']
    return JsonResponse({'status': 'ok'})