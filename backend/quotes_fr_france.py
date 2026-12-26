"""
Banque pédagogique officielle pour la France — Golden Word (الكلمة الذهبية)
Alignée sur les cycles de l'Éducation Nationale (Cycles 2, 3, 4, Lycée),
le périscolaire (MJC, médiathèques, ALSH), le FLE/CFA et les ateliers mémoire (EHPAD/Entreprises).
"""

QUOTES_FRANCE_DATA = [
    # --- Cycle 2 (CP - CE2) ---
    {
        'text': "Lire un mot chaque jour, c'est ajouter une nouvelle fenêtre ouverte sur le monde et l'imagination.",
        'language': 'fr',
        'category': 'Lecture & Vocabulaire',
        'author': 'Atelier Cycle 2 — France',
        'age_group': 'kids',
        'educational_level': 'Cycle 2 (CP - CE2)',
        'is_active': True
    },
    {
        'text': "Dans une addition comme dans une équipe de classe, chaque chiffre compte pour atteindre le bon résultat.",
        'language': 'fr',
        'category': 'Calcul mental',
        'author': 'Défi Maths — Cycle 2',
        'age_group': 'kids',
        'educational_level': 'Cycle 2 (CP - CE2)',
        'is_active': True
    },
    {
        'text': "Un bon camarade écoute avant de répondre et partage ses idées pour faire grandir tout le groupe.",
        'language': 'fr',
        'category': 'EMC & Vivre ensemble',
        'author': 'Charte de classe',
        'age_group': 'kids',
        'educational_level': 'Cycle 2 (CP - CE2)',
        'is_active': True
    },

    # --- Cycle 3 (CM1 - CM2 - 6e) ---
    {
        'text': "L'orthographe est la politesse de l'écriture : un accent bien placé éclaire toute une phrase.",
        'language': 'fr',
        'category': 'Français & Orthographe',
        'author': 'Atelier Langue — Cycle 3',
        'age_group': 'kids',
        'educational_level': 'Cycle 3 (CM1 - 6e)',
        'is_active': True
    },
    {
        'text': "En géométrie, le compas trace des cercles parfaits, mais c'est la curiosité qui élargit notre horizon.",
        'language': 'fr',
        'category': 'Mathématiques & Géométrie',
        'author': 'Laboratoire Maths — Cycle 3',
        'age_group': 'kids',
        'educational_level': 'Cycle 3 (CM1 - 6e)',
        'is_active': True
    },
    {
        'text': "De la source d'un fleuve jusqu'à l'estuaire, l'eau voyage sans relâche comme l'élève qui cherche à comprendre.",
        'language': 'fr',
        'category': 'Sciences & Géographie',
        'author': 'Découverte du monde — Cycle 3',
        'age_group': 'kids',
        'educational_level': 'Cycle 3 (CM1 - 6e)',
        'is_active': True
    },
    {
        'text': "Le calcul mental est le meilleur entraînement de l'esprit : dix secondes de réflexion valent mieux qu'une touche de calculatrice.",
        'language': 'fr',
        'category': 'Calcul mental',
        'author': 'Semaine des Mathématiques',
        'age_group': 'kids',
        'educational_level': 'Cycle 3 (CM1 - 6e)',
        'is_active': True
    },

    # --- Cycle 4 (5e - 4e - 3e / Collège) ---
    {
        'text': "En sciences, une hypothèse fausse n'est jamais un échec : c'est une boussole qui indique où chercher la vérité.",
        'language': 'fr',
        'category': 'Physique-Chimie & SVT',
        'author': 'Démarche d\'investigation — Cycle 4',
        'age_group': 'teens',
        'educational_level': 'Cycle 4 (5e - 3e)',
        'is_active': True
    },
    {
        'text': "La démocratie s'apprend au collège par le débat respectueux, l'argumentation claire et l'écoute de l'autre.",
        'language': 'fr',
        'category': 'EMC & Citoyenneté',
        'author': 'Parcours Citoyen — Collège',
        'age_group': 'teens',
        'educational_level': 'Cycle 4 (5e - 3e)',
        'is_active': True
    },
    {
        'text': "Résoudre une équation, c'est mener une enquête logique où chaque indice rapproche de la solution.",
        'language': 'fr',
        'category': 'Mathématiques & Logique',
        'author': 'Club Maths — Cycle 4',
        'age_group': 'teens',
        'educational_level': 'Cycle 4 (5e - 3e)',
        'is_active': True
    },
    {
        'text': "Les mots justes sont les outils de la liberté : plus notre vocabulaire est riche, plus notre pensée devient précise.",
        'language': 'fr',
        'category': 'Français & Éloquence',
        'author': 'Concours d\'éloquence — Collège',
        'age_group': 'teens',
        'educational_level': 'Cycle 4 (5e - 3e)',
        'is_active': True
    },
    {
        'text': "Comprendre l'histoire, c'est relier la mémoire d'hier aux choix responsables que nous construisons aujourd'hui.",
        'language': 'fr',
        'category': 'Histoire-Géographie',
        'author': 'Programme Histoire — Cycle 4',
        'age_group': 'teens',
        'educational_level': 'Cycle 4 (5e - 3e)',
        'is_active': True
    },

    # --- Lycée (2nde - 1re - Terminale) ---
    {
        'text': "Douter avec méthode est le premier pas vers l'esprit critique et la maîtrise du raisonnement scientifique.",
        'language': 'fr',
        'category': 'Philosophie & Esprit critique',
        'author': 'Grand Oral & Philosophie — Lycée',
        'age_group': 'teens',
        'educational_level': 'Lycée (2nde - Terminale)',
        'is_active': True
    },
    {
        'text': "Un algorithme performant obéit toujours à la clarté de l'intention humaine qui l'a conçu.",
        'language': 'fr',
        'category': 'Numérique & SNT/NSI',
        'author': 'Atelier Numérique — Lycée',
        'age_group': 'teens',
        'educational_level': 'Lycée (2nde - Terminale)',
        'is_active': True
    },
    {
        'text': "La littérature traverse les siècles parce qu'elle donne une voix universelle aux émotions et aux questions humaines.",
        'language': 'fr',
        'category': 'Lettres & Culture',
        'author': 'Bac de Français — Lycée',
        'age_group': 'teens',
        'educational_level': 'Lycée (2nde - Terminale)',
        'is_active': True
    },

    # --- Périscolaire, Médiathèques, MJC & Collectivités ---
    {
        'text': "Une médiathèque vivante transforme chaque rayon de livres en terrain de jeu, de partage et de découverte.",
        'language': 'fr',
        'category': 'Culture & Médiathèques',
        'author': 'Animation Périscolaire & MJC',
        'age_group': 'kids',
        'educational_level': 'Périscolaire / ALSH / Médiathèque',
        'is_active': True
    },
    {
        'text': "Protéger la biodiversité locale commence par un geste simple : observer, comprendre et respecter le vivant.",
        'language': 'fr',
        'category': 'Écologie & Territoire',
        'author': 'Projet Éco-Collectivité',
        'age_group': 'kids',
        'educational_level': 'Périscolaire / ALSH / Médiathèque',
        'is_active': True
    },

    # --- FLE (Français Langue Étrangère), CFA & Insertion ---
    {
        'text': "Apprendre une langue en jouant en équipe efface la peur de se tromper et libère l'expression orale.",
        'language': 'fr',
        'category': 'FLE & Expression orale',
        'author': 'Atelier FLE / Alliance Française',
        'age_group': 'adults',
        'educational_level': 'FLE / CFA / Insertion',
        'is_active': True
    },
    {
        'text': "Dans chaque métier d'apprentissage, la rigueur du geste s'allie toujours à la précision du vocabulaire technique.",
        'language': 'fr',
        'category': 'CFA & Formation professionnelle',
        'author': 'Réseau CFA / Missions Locales',
        'age_group': 'adults',
        'educational_level': 'FLE / CFA / Insertion',
        'is_active': True
    },

    # --- Ateliers Mémoire (EHPAD / Seniors) & Entreprise (Team-Building) ---
    {
        'text': "Les mots que l'on partage autour d'une table réveillent la mémoire, le rire et la complicité entre générations.",
        'language': 'fr',
        'category': 'Atelier Mémoire & Seniors',
        'author': 'Animation Intergénérationnelle / EHPAD',
        'age_group': 'adults',
        'educational_level': 'Atelier Mémoire / EHPAD',
        'is_active': True
    },
    {
        'text': "La force d'un collectif naît lorsque la rapidité individuelle se met au service de la stratégie d'équipe.",
        'language': 'fr',
        'category': 'Cohésion & Team-Building',
        'author': 'Séminaire & Formation',
        'age_group': 'adults',
        'educational_level': 'Entreprise & Formation',
        'is_active': True
    },
]


def seed_france_quotes(db, quote_model):
    """Injecte les citations pédagogiques de la version France sans dupliquer les entrées existantes."""
    added = 0
    try:
        existing_texts = {q.text for q in quote_model.query.all()}
        for item in QUOTES_FRANCE_DATA:
            if item['text'] not in existing_texts:
                db.session.add(quote_model(
                    text=item['text'],
                    language=item['language'],
                    category=item['category'],
                    author=item['author'],
                    age_group=item['age_group'],
                    educational_level=item['educational_level'],
                    is_active=item.get('is_active', True),
                    likes_count=0,
                    views_count=0
                ))
                existing_texts.add(item['text'])
                added += 1
        if added > 0:
            db.session.commit()
        print(f"🇫🇷 [Banque Pédagogique France] Synchronisation réussie : {added} citations France ajoutées.")
    except Exception as e:
        db.session.rollback()
        print(f"⚠️ [Banque France] Erreur lors de l'initialisation : {e}")
