"""
BASE DE CONNAISSANCES D'ARFA_EDUC
Version complète - 60+ sujets pédagogiques
"""

KNOWLEDGE_BASE = {

    # ==========================================================
    # LANGAGES DE PROGRAMMATION
    # ==========================================================

    "python": {
        "keywords": ["python", "langage python", "programmation python", "c'est quoi python", "python c'est quoi", "apprendre python", "débuter python"],
        "reponse": "🐍 Python est un langage de programmation idéal pour débuter. Il est utilisé dans le développement web, l'IA, la data science et l'automatisation. Commencez par les bases : variables, fonctions, classes, et boucles !\n\n📌 Ressources : docs.python.org, OpenClassrooms, Codecademy."
    },

    "java": {
        "keywords": ["java", "langage java", "programmation java", "jvm", "c'est quoi java", "java c'est quoi", "explique-moi java", "java explication", "apprendre java"],
        "reponse": "☕ Java est un langage de programmation orienté objet, portable et très utilisé en entreprise. Il fonctionne sur la JVM (Java Virtual Machine).\n\n📌 Utilisations : applications Android, applications web (Spring), systèmes d'information.\n📌 Ressources : docs.oracle.com, OpenClassrooms, Udemy."
    },

    "javascript": {
        "keywords": ["javascript", "js", "langage js", "node.js", "react", "angular", "vue", "c'est quoi javascript"],
        "reponse": "🌐 JavaScript est le langage du web ! Il permet de rendre les pages web interactives. Utilisé côté client (navigateur) et côté serveur (Node.js).\n\n📌 Frameworks : React, Angular, Vue.js.\n📌 Ressources : developer.mozilla.org, OpenClassrooms."
    },

    "php": {
        "keywords": ["php", "langage php", "développement web php", "laravel", "symfony", "c'est quoi php"],
        "reponse": "🖥️ PHP est un langage de script côté serveur très utilisé pour le développement web. Il alimente plus de 75% des sites web (WordPress, Facebook).\n\n📌 Frameworks : Laravel, Symfony.\n📌 Ressources : php.net, OpenClassrooms."
    },

    "cplusplus": {
        "keywords": ["c++", "cpp", "langage c++", "programmation c++", "c'est quoi c++"],
        "reponse": "⚡ C++ est un langage puissant dérivé du C. Il est utilisé dans les jeux vidéo, les systèmes d'exploitation, les moteurs 3D et les applications haute performance.\n\n📌 Ressources : cplusplus.com, OpenClassrooms."
    },

    "csharp": {
        "keywords": ["c#", "csharp", "langage c#", ".net", "unity", "c'est quoi c#"],
        "reponse": "🎮 C# (C Sharp) est un langage orienté objet développé par Microsoft. Il est utilisé avec le framework .NET pour les applications Windows, les jeux vidéo (Unity) et les applications web (ASP.NET)."
    },

    # ==========================================================
    # BASES DE DONNÉES
    # ==========================================================

    "sql": {
        "keywords": ["sql", "base de données", "bases", "mysql", "postgresql", "requête", "sgbd", "c'est quoi sql"],
        "reponse": "🗄️ SQL (Structured Query Language) est le langage standard pour interroger les bases de données relationnelles.\n\n📌 Opérations : SELECT (lire), INSERT (ajouter), UPDATE (modifier), DELETE (supprimer).\n📌 SGBD : MySQL, PostgreSQL, SQLite, Oracle.\n📌 Ressources : w3schools.com/sql/, OpenClassrooms."
    },

    "mongodb": {
        "keywords": ["mongodb", "nosql", "base de données nosql", "document", "c'est quoi mongodb"],
        "reponse": "📦 MongoDB est une base de données NoSQL orientée documents. Elle stocke les données au format JSON (BSON).\n\n📌 Avantages : flexibilité, scalabilité, performances.\n📌 Utilisations : applications modernes, big data."
    },

    # ==========================================================
    # RÉSEAUX ET SÉCURITÉ
    # ==========================================================

    "reseau": {
        "keywords": ["réseau", "tcp/ip", "osi", "routeur", "commutateur", "http", "c'est quoi un réseau"],
        "reponse": "🌍 Les réseaux informatiques permettent la communication entre machines. Le modèle OSI et la suite TCP/IP en sont les fondations.\n\n📌 Protocoles : HTTP, HTTPS, FTP, DNS, TCP, UDP.\n📌 Équipements : routeur, commutateur (switch), pare-feu (firewall)."
    },

    "securite": {
        "keywords": ["sécurité", "cybersécurité", "hacking", "protection", "firewall", "chiffrement", "c'est quoi la cybersécurité"],
        "reponse": "🛡️ La cybersécurité protège les systèmes, réseaux et données contre les cyberattaques.\n\n📌 Bonnes pratiques : mots de passe forts, authentification à deux facteurs (2FA), chiffrement des données, mises à jour régulières.\n📌 Menaces : virus, ransomware, phishing, DDoS."
    },

    "cloud": {
        "keywords": ["cloud", "aws", "azure", "gcp", "nuage", "hébergement", "c'est quoi le cloud"],
        "reponse": "☁️ Le Cloud Computing offre des ressources informatiques à la demande (serveurs, stockage, bases de données).\n\n📌 Fournisseurs : AWS (Amazon), Azure (Microsoft), GCP (Google).\n📌 Avantages : évolutivité, coût à l'usage, disponibilité mondiale."
    },

    "devops": {
        "keywords": ["devops", "ci/cd", "docker", "kubernetes", "gitlab", "jenkins", "c'est quoi devops"],
        "reponse": "🚀 DevOps est une culture qui fusionne le développement (Dev) et les opérations (Ops).\n\n📌 Outils : Docker (conteneurs), Kubernetes (orchestration), GitLab CI/CD, Jenkins.\n📌 Objectif : automatiser les déploiements, assurer la qualité du logiciel."
    },

    "git": {
        "keywords": ["git", "github", "version", "commit", "branch", "clone", "repository", "c'est quoi git"],
        "reponse": "📂 Git est le système de contrôle de version le plus utilisé. Il permet de suivre l'historique des modifications d'un projet.\n\n📌 Commandes : git init, git add, git commit, git push, git pull, git branch.\n📌 Plateformes : GitHub, GitLab, Bitbucket."
    },

    # ==========================================================
    # MATHÉMATIQUES
    # ==========================================================

    "algebre": {
        "keywords": ["algèbre", "équation", "inconnue", "fonction", "polynôme", "c'est quoi l'algèbre"],
        "reponse": "📐 L'algèbre est la branche des mathématiques qui étudie les structures algébriques et les équations.\n\n📌 Équations : du premier degré (ax + b = 0), du second degré (ax² + bx + c = 0).\n📌 Polynômes : outils de modélisation en physique, économie, ingénierie."
    },

    "analyse": {
        "keywords": ["analyse", "calcul", "intégrale", "dérivée", "fonction", "limite", "suite", "c'est quoi l'analyse"],
        "reponse": "📈 L'analyse mathématique étudie les fonctions, les limites, les dérivées et les intégrales.\n\n📌 Dérivée : mesure la variation instantanée.\n📌 Intégrale : calcule l'aire sous une courbe.\n📌 Applications : physique, économie, ingénierie."
    },

    "statistiques": {
        "keywords": ["statistiques", "moyenne", "médiane", "écart-type", "probabilité", "loi", "c'est quoi les statistiques"],
        "reponse": "📊 Les statistiques permettent de collecter, analyser et interpréter des données.\n\n📌 Indicateurs : moyenne, médiane, écart-type, variance.\n📌 Probabilités : étude des lois de probabilité.\n📌 Domaines : sciences, économie, marketing, IA."
    },

    # ==========================================================
    # SCIENCES
    # ==========================================================

    "physique": {
        "keywords": ["physique", "mécanique", "énergie", "électricité", "magnétisme", "thermodynamique", "c'est quoi la physique"],
        "reponse": "⚛️ La physique est la science qui étudie les lois fondamentales de l'univers.\n\n📌 Branches : mécanique (forces, mouvement), électricité, magnétisme, optique, thermodynamique.\n📌 Applications : technologies modernes (électronique, énergie, transport)."
    },

    "chimie": {
        "keywords": ["chimie", "atome", "molécule", "réaction", "équation chimique", "tableau périodique", "c'est quoi la chimie"],
        "reponse": "🧪 La chimie étudie la composition, la structure et les transformations de la matière.\n\n📌 Éléments : classés dans le tableau périodique.\n📌 Réactions : transformations des molécules.\n📌 Domaines : biologie, pharmacie, industrie."
    },

    # ==========================================================
    # MÉTHODES DE TRAVAIL
    # ==========================================================

    "pomodoro": {
        "keywords": ["pomodoro", "méthode de travail", "concentration", "étude", "productivité", "c'est quoi la méthode pomodoro"],
        "reponse": "🍅 La méthode Pomodoro est une technique de gestion du temps très efficace pour les études.\n\n📌 Principe : 25 minutes de travail intense, suivies de 5 minutes de pause.\n📌 Cycle : après 4 cycles (2 heures), pause de 15 à 30 minutes.\n📌 Avantages : amélioration de la concentration et de la productivité."
    },

    "conseils_etude": {
        "keywords": ["conseil d'étude", "apprendre", "mémoriser", "révision", "fiche", "comment bien réviser"],
        "reponse": "💡 Pour bien apprendre :\n\n1️⃣ Espacez vos révisions (méthode de la répétition espacée)\n2️⃣ Alternez les matières pour éviter la fatigue\n3️⃣ Testez-vous régulièrement avec des quiz\n4️⃣ Révisez dans un environnement calme\n5️⃣ Utilisez des fiches de révision pour synthétiser l'essentiel"
    },

    "motivation": {
        "keywords": ["motivation", "découragement", "conseil", "encouragement", "réussite", "se motiver"],
        "reponse": "🌟 L'apprentissage est un marathon, pas un sprint. Ne vous découragez pas face aux difficultés.\n\n📌 Conseils :\n• Fixez-vous des objectifs clairs\n• Célébrez vos progrès (même petits)\n• N'hésitez pas à demander de l'aide\n• Rappelez-vous pourquoi vous avez commencé\n\n💪 Vous êtes capable de grandes choses !"
    },

    # ==========================================================
    # OUTILS ET TECHNOLOGIES
    # ==========================================================

    "vscode": {
        "keywords": ["vscode", "visual studio code", "éditeur", "code", "ide", "c'est quoi vscode"],
        "reponse": "💻 Visual Studio Code (VS Code) est l'éditeur de code le plus populaire.\n\n📌 Avantages : gratuit, open-source, supporte tous les langages, extensions multiples (Python, Java, Git, etc.).\n📌 Fonctionnalités : débogage, complétion intelligente, intégration Git."
    },

    "docker": {
        "keywords": ["docker", "conteneur", "container", "image", "microservices", "c'est quoi docker"],
        "reponse": "🐳 Docker permet de créer et exécuter des applications dans des conteneurs (environnements isolés).\n\n📌 Principe : un conteneur contient le code et toutes ses dépendances.\n📌 Avantages : portabilité, reproductibilité, isolation."
    },

    "linux": {
        "keywords": ["linux", "ubuntu", "debian", "terminal", "bash", "système d'exploitation", "c'est quoi linux"],
        "reponse": "🐧 Linux est un système d'exploitation open-source, sécurisé et très utilisé sur les serveurs.\n\n📌 Distributions : Ubuntu, Debian, Fedora, CentOS.\n📌 Compétence clé : maîtrise de la ligne de commande (Bash)."
    },

    # ==========================================================
    # ÉDUCATION ET RESSOURCES
    # ==========================================================

    "coursera": {
        "keywords": ["coursera", "udemy", "openclassrooms", "formation en ligne", "mooc", "plateforme de cours"],
        "reponse": "🌎 Les plateformes de MOOCs proposent des milliers de formations en ligne, souvent certifiantes.\n\n📌 Plateformes : Coursera, Udemy, OpenClassrooms, edX, FUN-MOOC.\n📌 Avantages : apprentissage à son rythme, diversité des sujets (programmation, gestion, langues)."
    },

    "bibliotheque": {
        "keywords": ["bibliothèque", "livre", "pdf", "documentation", "manuel", "ressource pédagogique"],
        "reponse": "📖 Pour approfondir vos connaissances :\n\n• Google Scholar : articles scientifiques\n• Documentation officielle : docs.python.org, docs.djangoproject.com\n• Bibliothèques universitaires (en ligne ou physiques)\n• Z-Library (attention aux droits d'auteur)"
    },

    # ==========================================================
    # INTELLIGENCE ARTIFICIELLE (NOUVEAU)
    # ==========================================================

    "ia_generale": {
        "keywords": ["intelligence artificielle", "ia", "ia générale", "c'est quoi l'ia", "définition ia"],
        "reponse": "🧠 L'intelligence artificielle (IA) est la simulation de l'intelligence humaine par des machines. Elle regroupe plusieurs sous-domaines :\n\n• **Machine Learning** : apprentissage automatique à partir de données\n• **Deep Learning** : réseaux de neurones profonds\n• **NLP** : traitement du langage naturel\n• **Vision par ordinateur** : analyse d'images et de vidéos\n\n📌 Exemples : ChatGPT, assistants vocaux, voitures autonomes."
    },

    "machine_learning": {
        "keywords": ["machine learning", "apprentissage automatique", "classification", "régression", "clustering", "scikit-learn"],
        "reponse": "📊 Le Machine Learning est une sous-catégorie de l'IA qui permet aux machines d'apprendre à partir de données.\n\n📌 Types d'apprentissage :\n• Supervisé : classification (ex: détection de spam), régression (ex: prédiction de prix)\n• Non supervisé : clustering (ex: segmentation de clients)\n• Renforcé : apprentissage par essais-erreurs\n\n📌 Bibliothèques : Scikit-learn, TensorFlow, PyTorch."
    },

    "deep_learning": {
        "keywords": ["deep learning", "réseau de neurones", "neurone", "cnn", "rnn", "tensorflow", "pytorch"],
        "reponse": "🧬 Le Deep Learning est une sous-catégorie du Machine Learning utilisant des réseaux de neurones profonds (plusieurs couches).\n\n📌 Types de réseaux :\n• CNN (Convolutional Neural Networks) : pour les images\n• RNN (Recurrent Neural Networks) : pour les séries temporelles et le texte\n• Transformers : pour le traitement du langage (ex: GPT, BERT)\n\n📌 Bibliothèques : TensorFlow, PyTorch, Keras."
    },

    "nlp": {
        "keywords": ["nlp", "traitement du langage", "gpt", "chatgpt", "bert", "analyse de texte"],
        "reponse": "💬 Le NLP (Natural Language Processing) est le traitement du langage naturel par les machines.\n\n📌 Applications :\n• Chatbots (ex: ChatGPT)\n• Analyse de sentiment\n• Traduction automatique\n• Résumé de texte\n• Reconnaissance d'entités nommées\n\n📌 Modèles : GPT, BERT, T5, LLaMA."
    },

    "vision": {
        "keywords": ["vision par ordinateur", "reconnaissance d'images", "détection d'objets", "opencv", "yolo"],
        "reponse": "📷 La vision par ordinateur permet aux machines d'analyser et d'interpréter des images et des vidéos.\n\n📌 Applications :\n• Reconnaissance faciale\n• Détection d'objets (YOLO, R-CNN)\n• Segmentation d'images\n• OCR (reconnaissance de texte)\n• Voitures autonomes\n\n📌 Bibliothèques : OpenCV, TensorFlow, PyTorch."
    },

    # ==========================================================
    # CYBERSÉCURITÉ (NOUVEAU)
    # ==========================================================

    "cybersecurite": {
        "keywords": ["cybersécurité", "sécurité informatique", "protection", "hacking", "sécurité"],
        "reponse": "🛡️ La cybersécurité protège les systèmes, réseaux et données contre les cyberattaques.\n\n📌 Domaines :\n• Sécurité réseau (firewall, IDS/IPS)\n• Sécurité des applications\n• Sécurité des données (chiffrement)\n• Sécurité des identités (authentification, IAM)\n• Réponse aux incidents"
    },

    "chiffrement": {
        "keywords": ["chiffrement", "cryptage", "aes", "rsa", "ssl", "tls", "crypter"],
        "reponse": "🔐 Le chiffrement transforme des données en un format illisible sans la clé de décryptage.\n\n📌 Types de chiffrement :\n• Symétrique (AES, DES) : même clé pour chiffrer et déchiffrer\n• Asymétrique (RSA, ECC) : clé publique pour chiffrer, clé privée pour déchiffrer\n• SSL/TLS : sécurise la communication sur Internet (le cadenas 🔒 dans votre navigateur)"
    },

    "authentification": {
        "keywords": ["authentification", "2fa", "double authentification", "mots de passe", "connexion sécurisée"],
        "reponse": "🔑 L'authentification est le processus de vérification de l'identité d'un utilisateur.\n\n📌 Méthodes d'authentification :\n• Mot de passe (le plus courant)\n• 2FA (authentification à deux facteurs)\n• Biométrie (empreinte, reconnaissance faciale)\n• Token (JWT, OAuth)\n• Certificats numériques"
    },

    "menaces": {
        "keywords": ["virus", "malware", "ransomware", "phishing", "ddos", "attaque informatique"],
        "reponse": "⚠️ Principales menaces informatiques :\n\n• **Virus** : programme malveillant qui se propage\n• **Malware** : logiciel malveillant (virus, spyware, trojan)\n• **Ransomware** : bloque les données et demande une rançon\n• **Phishing** : hameçonnage (email frauduleux)\n• **DDoS** : attaque par déni de service (saturation de serveur)\n• **Zero-day** : faille non connue du public"
    },

    # ==========================================================
    # ALGORITHMES (NOUVEAU)
    # ==========================================================

    "algorithme": {
        "keywords": ["algorithme", "algorithme informatique", "logique", "c'est quoi un algorithme"],
        "reponse": "📋 Un algorithme est une suite d'instructions logiques pour résoudre un problème ou effectuer une tâche.\n\n📌 Caractéristiques d'un bon algorithme :\n• Clarté : facile à comprendre\n• Efficacité : rapide (complexité faible)\n• Correction : donne le bon résultat\n• Terminaison : s'arrête après un nombre fini d'étapes"
    },

    "tri": {
        "keywords": ["tri", "trier", "tri à bulle", "tri rapide", "tri fusion", "tri insertion"],
        "reponse": "📊 Les algorithmes de tri classent les éléments d'une liste.\n\n📌 Principaux tris :\n• **Tri à bulle** : simple mais lent (O(n²))\n• **Tri rapide (QuickSort)** : rapide en pratique (O(n log n))\n• **Tri fusion (MergeSort)** : stable, rapide (O(n log n))\n• **Tri insertion** : efficace pour petites listes\n• **Tri par tas (HeapSort)** : O(n log n) avec mémoire limitée"
    },

    "recherche": {
        "keywords": ["recherche", "recherche binaire", "dichotomie", "recherche séquentielle"],
        "reponse": "🔍 Les algorithmes de recherche permettent de trouver un élément dans une structure de données.\n\n📌 Types :\n• Recherche séquentielle (linéaire) : O(n) - parcourt tous les éléments\n• Recherche binaire : O(log n) - sur une liste triée (diviser pour régner)\n• Recherche par hachage : O(1) - avec une table de hachage (HashMap)"
    },

    "recursivite": {
        "keywords": ["récursivité", "fonction récursive", "récursion", "appel récursif"],
        "reponse": "🔄 La récursivité est une technique où une fonction s'appelle elle-même pour résoudre un problème.\n\n📌 Exemple classique : factorielle\n• 5! = 5 × 4 × 3 × 2 × 1\n• Fonction récursive : n! = n × (n-1)!\n\n📌 Applications : parcours d'arbres (DFS), algorithmes de tri (QuickSort), résolution de problèmes complexes."
    },

    "complexite": {
        "keywords": ["complexité", "big o", "o(n)", "o(log n)", "performance", "algorithme complexité"],
        "reponse": "📈 La complexité algorithmique mesure les performances d'un algorithme en fonction de la taille des données (n).\n\n📌 Notations Big O (du meilleur au pire) :\n• **O(1)** : constant (ex: accès tableau)\n• **O(log n)** : logarithmique (ex: recherche binaire)\n• **O(n)** : linéaire (ex: recherche séquentielle)\n• **O(n log n)** : quasi-linéaire (ex: tri rapide)\n• **O(n²)** : quadratique (ex: tri à bulle)\n• **O(2^n)** : exponentiel (ex: force brute)\n• **O(n!)** : factoriel (ex: problème du voyageur de commerce)"
    },

    "structures_donnees": {
        "keywords": ["structure de données", "tableau", "liste", "pile", "file", "arbre", "graphe", "dictionnaire"],
        "reponse": "📦 Une structure de données est un format organisé pour stocker et manipuler des données.\n\n📌 Principales structures :\n• **Tableau** : accès rapide par index\n• **Liste chaînée** : insertion/suppression rapide\n• **Pile (Stack)** : LIFO (Last In, First Out)\n• **File (Queue)** : FIFO (First In, First Out)\n• **Arbre** : hiérarchique (ex: arbre binaire, arbre de recherche)\n• **Graphe** : relations entre nœuds (ex: réseau social, carte)\n• **Dictionnaire / Hashmap** : accès par clé, O(1)"
    },

    # ==========================================================
    # PLATEFORME E-LEARNING (EXISTANT)
    # ==========================================================

    "plateforme": {
        "keywords": ["plateforme", "site", "application", "comment ça marche", "fonctionnement", "c'est quoi cette plateforme"],
        "reponse": "📚 Cette plateforme E-Learning vous permet de créer des cours, d'ajouter des leçons, de suivre votre progression et de discuter avec moi !\n\n📌 Fonctionnalités :\n• Inscription et authentification\n• Création et gestion de cours\n• Quiz et évaluations\n• Certificats PDF\n• Forum de discussion\n• Chatbot intelligent"
    },

    "progression": {
        "keywords": ["progression", "avancement", "ou j'en suis", "statut", "suivi", "ma progression"],
        "reponse": "📊 Votre progression est suivie dans le tableau de bord.\n\n📌 Vous pouvez voir :\n• Les cours que vous avez commencés\n• Les leçons terminées\n• Le temps passé sur chaque cours\n• Vos résultats aux quiz"
    },

    "cours": {
        "keywords": ["cours", "formation", "apprendre", "leçon", "matière", "comment trouver un cours"],
        "reponse": "📚 Sur notre plateforme, vous avez accès à des cours organisés par catégories et niveaux.\n\n📌 Chaque cours contient :\n• Des leçons (texte, vidéo, PDF)\n• Des quiz pour tester vos connaissances\n• Un forum pour discuter\n\nVous pouvez créer vos propres cours et les partager avec d'autres apprenants !"
    },

    "inscription": {
        "keywords": ["inscription", "compte", "s'inscrire", "créer compte", "créer un compte"],
        "reponse": "📝 Pour vous inscrire :\n\n1️⃣ Cliquez sur 'Inscription' dans le menu\n2️⃣ Remplissez le formulaire : nom, email, matricule, téléphone, niveau d'étude, mot de passe\n3️⃣ Choisissez votre rôle : Étudiant ou Enseignant\n4️⃣ Validez et commencez à apprendre !\n\n📌 C'est gratuit !"
    },

    "connexion": {
        "keywords": ["connexion", "login", "se connecter", "identifiants", "se logger"],
        "reponse": "🔐 Pour vous connecter :\n\n• Utilisez votre nom d'utilisateur et votre mot de passe\n• Si vous avez oublié vos identifiants, contactez l'administrateur\n• Vous serez redirigé vers votre tableau de bord"
    },

    "recommandation": {
        "keywords": ["recommandation", "conseil", "suggestion", "quoi apprendre", "que faire"],
        "reponse": "💡 Je vous recommande de :\n\n1️⃣ Commencer par un cours de niveau débutant\n2️⃣ Suivre les leçons dans l'ordre\n3️⃣ Prendre des notes\n4️⃣ Poser des questions (à moi ou à votre instructeur)\n5️⃣ Pratiquer régulièrement !"
    },

    "certificat": {
        "keywords": ["certificat", "attestation", "diplôme", "validation", "obtenir un certificat"],
        "reponse": "🎓 Les certificats sont générés automatiquement lorsque vous terminez toutes les leçons d'un cours.\n\n📌 Comment obtenir un certificat :\n1️⃣ Suivre toutes les leçons du cours\n2️⃣ Les marquer comme 'terminées'\n3️⃣ Cliquer sur 'Télécharger certificat' dans la page du cours\n4️⃣ Le PDF est généré et téléchargé !"
    },

    "quiz": {
        "keywords": ["quiz", "test", "évaluation", "qcm", "question", "passer un quiz"],
        "reponse": "❓ Les quiz sont des évaluations interactives qui vous permettent de tester vos connaissances.\n\n📌 Fonctionnalités :\n• Questions à choix multiples\n• Correction automatique\n• Score en pourcentage\n• Historique des tentatives\n• Seuil de réussite (70% pour valider)"
    },

    "abonnement": {
        "keywords": ["abonnement", "payant", "gratuit", "forfait", "mobile money", "prix"],
        "reponse": "💰 Nous proposons plusieurs formules d'abonnement :\n\n🆓 **Gratuit** : accès aux cours gratuits\n📅 **Mensuel** : 5000 FCFA/mois, accès complet\n🌟 **Annuel** : 50000 FCFA/an, accès complet avec certificats\n\n📌 Paiement : Mobile Money (MTN/Orange) au numéro 6X XX XX XX XX"
    },

    "matricule": {
        "keywords": ["matricule", "mat", "numéro étudiant", "identifiant", "matricule étudiant"],
        "reponse": "📋 Votre matricule est un numéro d'identification unique qui vous est attribué lors de l'inscription.\n\n📌 Format : MAT-2026-001\n📌 Utilisation : identification sur la plateforme"
    },

    "forum": {
        "keywords": ["forum", "discussion", "sujet", "message", "communauté", "poser une question"],
        "reponse": "💬 Le forum est un espace d'échange entre les étudiants et les enseignants.\n\n📌 Fonctionnalités :\n• Créer des sujets de discussion\n• Répondre aux questions\n• Partager des ressources\n• Chaque cours possède son propre forum"
    },

    "evaluation": {
        "keywords": ["évaluation", "note", "étoile", "avis", "feedback", "donner un avis"],
        "reponse": "⭐ Vous pouvez évaluer les cours que vous suivez !\n\n📌 Comment :\n1️⃣ Allez dans la page du cours\n2️⃣ Donnez une note de 1 à 5 étoiles\n3️⃣ Laissez un commentaire\n4️⃣ Votre avis aide les autres apprenants !"
    },

    "metier": {
        "keywords": ["métier", "carrière", "développeur", "data scientist", "web", "emploi", "devenir développeur"],
        "reponse": "💼 Les métiers du numérique sont en pleine expansion !\n\n📌 Exemples :\n• Développeur web (frontend/backend)\n• Data Scientist\n• DevOps Engineer\n• Ingénieur IA\n• Chef de projet digital\n\n📌 Compétences recherchées : Python, JavaScript, Cloud, SQL, Git.\n📌 Continuez à apprendre, l'avenir vous appartient !"
    },

    "telephone": {
        "keywords": ["téléphone", "numéro", "contact", "assistance", "help", "support"],
        "reponse": "📞 Pour toute assistance :\n\n• Contactez l'administrateur via la plateforme\n• Utilisez le chatbot Arfa_educ pour des questions générales\n• Référence pour les paiements Mobile Money : 6X XX XX XX XX"
    },

    "niveau_etude": {
        "keywords": ["niveau d'étude", "étude", "scolarité", "classe", "licence", "master", "bac"],
        "reponse": "🎓 Votre niveau d'étude est renseigné dans votre profil lors de l'inscription.\n\n📌 Options disponibles :\n• Aucun\n• Baccalauréat\n• Licence 1, 2, 3\n• Master 1, 2\n• Doctorat\n• Autre\n\nVous pouvez le modifier dans votre profil."
    }
}

def get_response_by_keywords(message):
    """Trouver une réponse en fonction des mots-clés dans le message"""
    message = message.lower()
    
    for key, value in KNOWLEDGE_BASE.items():
        for keyword in value["keywords"]:
            if keyword in message:
                return value["reponse"]
    
    return None