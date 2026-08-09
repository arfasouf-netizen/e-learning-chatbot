"""
Système d'entraînement du chatbot
Permet d'ajouter de nouvelles connaissances
"""

import json
import os
from datetime import datetime

# Fichier où seront stockées les connaissances apprises
KNOWLEDGE_FILE = 'chatbot_app/learned_knowledge.json'

def load_learned_knowledge():
    """Charger les connaissances apprises"""
    if os.path.exists(KNOWLEDGE_FILE):
        try:
            with open(KNOWLEDGE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_learned_knowledge(data):
    """Sauvegarder les connaissances apprises"""
    with open(KNOWLEDGE_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def learn_new_response(question, answer):
    """Apprendre une nouvelle réponse"""
    data = load_learned_knowledge()
    
    # Créer un ID unique basé sur la question
    question_id = str(hash(question))[:8]
    
    data[question_id] = {
        'question': question,
        'answer': answer,
        'learned_at': datetime.now().isoformat(),
        'score': 1  # Pour le système de pertinence
    }
    
    save_learned_knowledge(data)
    return True

def get_learned_response(message):
    """Chercher une réponse dans les connaissances apprises"""
    data = load_learned_knowledge()
    message_lower = message.lower()
    
    best_match = None
    best_score = 0
    
    for key, value in data.items():
        question_lower = value['question'].lower()
        # Vérifier si la question est similaire
        if message_lower in question_lower or question_lower in message_lower:
            score = len(set(message_lower.split()) & set(question_lower.split()))
            if score > best_score:
                best_score = score
                best_match = value
    
    if best_match and best_score > 1:
        return best_match['answer']
    
    return None

def get_all_learned():
    """Récupérer toutes les connaissances apprises"""
    return load_learned_knowledge()