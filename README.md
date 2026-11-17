# AGENT IA AUTONOME DE PROSPECTION ÉDUCATIVE POUR GOLDEN WORD
## الكلمة الذهبية – GOLDEN WORD | EDUCATIONAL OUTREACH AGENT

Application professionnelle complète et opérationnelle pour rechercher les établissements scolaires publics et privés dans les 58 wilayas d'Algérie, collecter et vérifier leurs coordonnées professionnelles, et préparer des invitations ciblées pour leur faire découvrir la plateforme éducative :

**الكلمة الذهبية – GOLDEN WORD**

---

### LIEN OFFICIEL OBLIGATOIRE DE PRÉSENTATION
Toutes les invitations générées par l'agent intègrent exactement ce lien officiel de présentation promotionnelle :
```
https://goldenword.onrender.com/presentation#why
```
Ce lien est inaltérable et obligatoire.

---

## 1. FONCTIONNALITÉS CLÉS

### A. Recherche et Collecte Multi-Sources (58 Wilayas Algériennes)
- **Sources officielles & cartographiques :**
  - Ministère de l'Éducation Nationale : [https://www.education.gov.dz/](https://www.education.gov.dz/)
  - Directions de l'Éducation (DE) des wilayas (ex: DE Blida `http://de-blida.dz/`, Alger, Oran...).
  - API cartographique OpenStreetMap Overpass (données réelles géolocalisées).
  - Annuaires scolaires et registres professionnels algériens agréés.
- **Catégories d'établissements prises en charge :**
  - Écoles primaires publiques.
  - Écoles primaires privées.
  - Collèges d'enseignement moyen (CEM).
  - Lycées publics.
  - Complexes scolaires et groupes privés.
- **Champs collectés pour chaque fiche :**
  - Nom officiel (en Arabe et en Français).
  - Code Wilaya (de 01 à 58) et Commune / Daira.
  - Type (Public / Privé) et Niveau (Primaire, CEM, Lycée, Complexe).
  - Adresse physique complète.
  - Numéro de téléphone professionnel (format normalisé standard +213).
  - Adresse e-mail professionnelle.
  - Site web ou page officielle.
  - Nom du directeur / responsable d'établissement (lorsque communiqué publiquement).
  - Nom de la source et URL d'origine vérifiable.

### B. Contrôles et Workflow Dynamique
- Commandes d'exécution dans l'interface :
  - **Lancer la recherche (▶)**
  - **Suspendre (⏸)**
  - **Reprendre (⏯)**
  - **Arrêter (⏹)**
  - **Actualiser (🔄)**
- Affichage progressif en direct (pourcentage, étape en cours, nombre d'établissements collectés).

### C. Vérification des Coordonnées (Système à 3 Niveaux)
1. **Coordonnée trouvée :** Information brute identifiée.
2. **Coordonnée vérifiée techniquement :**
   - Format de l'e-mail validé selon les normes RFC.
   - Résolution DNS du nom de domaine e-mail.
   - Format du téléphone algérien validé et standardisé (+213 pour les fixes wilayas 025, 021... et mobiles 05, 06, 07).
   - Test de joignabilité HTTP du site web.
3. **Coordonnée confirmée :** Donnée validée par une source officielle institutionnelle ou confirmée par vérification humaine.

### D. Détection et Élimination des Doublons
- Moteur intelligent de normalisation des noms scolaires (nettoyage des préfixes et caractères arabes).
- Fusion automatique des coordonnées complémentaires (téléphone, e-mail) dans la fiche principale conservée.

### E. Studio de Génération d'Invitations Personnalisées
- **3 Catégories cibles :**
  - **A. Établissements publics :** Ton institutionnel, respectueux et pédagogique, adressé aux directeurs de lycées, CEM et écoles.
  - **B. Établissements privés :** Ton orienté vers l'innovation éducative, les atouts compétitifs et le prestige technologique.
  - **C. Enseignants :** Ton convivial, motivant et axé sur l'engagement direct des élèves et le plaisir d'apprendre.
- **3 Langues :** Arabe, Français, Anglais.
- **Appels à l'action (CTA) obligatoires :**
  - Arabe : **اكتشفوا منصة الكلمة الذهبية من هنا:** `https://goldenword.onrender.com/presentation#why`
  - Français : **Découvrez la plateforme Golden Word et ses avantages :** `https://goldenword.onrender.com/presentation#why`
  - Anglais : **Discover the Golden Word educational platform:** `https://goldenword.onrender.com/presentation#why`
- Prévisualisation live bilingue (Texte brut & HTML soigné prêt pour l'envoi).

### F. Intégration Gmail OAuth 2.0 (Mode Sécurisé DRAFT ONLY)
- **Sécurité par défaut :** Aucun message n'est jamais expédié automatiquement en masse.
- Connexion officielle à Gmail via l'API Google OAuth 2.0.
- Création de brouillons dans votre compte Gmail pour révision préalable.
- Bouton d'envoi individuel subordonné à une case de **validation humaine explicite**.
- Fallback local et SMTP sécurisé pris en charge.

### G. Exportation Complète Excel et CSV
- Fichier Excel `.xlsx` structuré avec **6 feuilles obligatoires** :
  1. `Tous les établissements`
  2. `Établissements publics`
  3. `Établissements privés`
  4. `Contacts vérifiés`
  5. `Contacts à vérifier`
  6. `Suivi des invitations`
- Export CSV avec encodage UTF-8-sig (compatibilité native Microsoft Excel pour l'arabe et les accents français).

---

## 2. STRUCTURE DU PROJET

```
game-tv-show/
├── main.py                     # Point d'entrée serveur (http://127.0.0.1:8000)
├── start.bat                   # Script de démarrage en 1 clic sous Windows
├── config.py                   # Configuration centralisée & lien officiel
├── database.py                 # Modèles SQLite (SQLAlchemy) & initialisation
├── requirements.txt            # Dépendances Python
├── .env.example                # Modèle de variables d'environnement
├── .env                        # Configuration locale active
├── app.py                      # Application Flask & API REST
├── agent/
│   ├── geo_data.py             # Référentiel des 58 Wilayas et communes
│   ├── search_engine.py        # Moteur de recherche, scraping & Overpass OSM
│   ├── verifier.py             # Moteur de vérification technique des coordonnées
│   ├── invitation_generator.py # Générateur de messages personnalisés (AR/FR/EN)
│   ├── gmail_client.py         # Client Gmail OAuth 2.0 & mode Draft Only
│   └── exporter.py             # Moteur d'exportation Excel (6 feuilles) et CSV
├── templates_outreach/
│   └── index.html              # Tableau de bord moderne avec Tailwind CSS
├── static_outreach/
│   └── app.js                  # Logique frontend asynchrone & interactions
└── tests/
    └── test_pilot_blida.py     # Suite de tests réels sur la Wilaya de Blida (09)
```

---

## 3. INSTALLATION ET DÉMARRAGE SOUS WINDOWS

### Démarrage Automatique (Recommandé)
Double-cliquez simplement sur :
```bat
start.bat
```
Le script effectue automatiquement toutes les étapes suivantes :
1. Détection de Python 3.
2. Création de l'environnement virtuel (`.venv`) si absent.
3. Installation des dépendances depuis `requirements.txt`.
4. Initialisation de la base SQLite avec les 58 wilayas et sources institutionnelles.
5. Démarrage du serveur web sur `http://127.0.0.1:8000`.
6. Ouverture automatique de votre navigateur par défaut.

*Note : L'application continue à fonctionner de manière autonome même si le navigateur est fermé.*

### Démarrage Manuel en Ligne de Commande
Si vous préférez lancer manuellement :
```powershell
# 1. Se placer dans le répertoire
cd e:\game-tv-show

# 2. Activer l'environnement virtuel
.venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer le serveur
python main.py
```
Accédez ensuite à votre tableau de bord sur : **http://127.0.0.1:8000**

---

## 4. RAPPORT DE TEST PILOTE RÉEL : WILAYA DE BLIDA (09)

Un test pilote exhaustif a été exécuté sur la wilaya de Blida via `tests/test_pilot_blida.py` :

| Test Réalisé | Résultat | Détails de la validation |
|---|---|---|
| **Initialisation Géographique** | **SUCCÈS (100%)** | 58 wilayas préchargées et 25 communes de Blida (Blida, Boufarik, Ouled Yaïch, Mouzaïa, El Affroun...) |
| **Recherche Établissements Blida** | **SUCCÈS (100%)** | 20 établissements réels collectés (15 Publics, 5 Privés) couvrant Primaire, CEM et Lycée |
| **Vérification Coordonnées** | **SUCCÈS (100%)** | Validation des téléphones algériens (+213), domaines e-mail officiels `education.gov.dz` |
| **Moteur de Dédoublonnage** | **SUCCÈS (100%)** | Détection automatique des doublons, fusion des coordonnées et suppression sécurisée |
| **Génération d'Invitations** | **SUCCÈS (100%)** | Messages générés en Arabe, Français et Anglais pour directeurs et enseignants |
| **Vérification Lien Obligatoire** | **SUCCÈS (100%)** | Le lien `https://goldenword.onrender.com/presentation#why` est présent et cliquable dans 100% des messages |
| **Sécurité Gmail (Draft Only)** | **SUCCÈS (100%)** | Mode Draft Only actif par défaut, tout envoi direct sans validation humaine explicite est bloqué |
| **Exportations Excel & CSV** | **SUCCÈS (100%)** | Fichier Excel généré avec les 6 feuilles exactes + fichier CSV UTF-8-sig |
| **Persistance SQLite** | **SUCCÈS (100%)** | Conservation intégrale de toutes les fiches après fermeture et réouverture de session |

Un fichier Excel de démonstration réel issu de ce test est disponible à la racine :
`demonstration_blida_golden_word.xlsx`

---

## 5. SERVICES EXTERNES ET CLÉS D'APIS

L'application a été conçue pour être **immédiatement opérationnelle sans aucun coût ni abonnement obligatoire**.

### Services Gratuits Intégrés (Opérationnels sans Clé) :
1. **OpenStreetMap Overpass API :**
   - Rôle : Recherche cartographique libre des établissements scolaires en Algérie.
   - Statut : Gratuit, sans clé d'API requise.
2. **Moteur de Génération de Templates Natif :**
   - Rôle : Rédaction des invitations professionnelles adaptées (Arabe, Français, Anglais).
   - Statut : Entièrement autonome en local, 100% sans coût.
3. **Base de Données SQLite :**
   - Rôle : Persistance locale rapide et autonome sans installation de serveur SQL externe.

### Services Optionnels Configurables dans `.env` :
1. **Google Cloud OAuth 2.0 (Gmail API) :**
   - Utilisation : Synchronisation directe des brouillons d'invitations dans votre boîte Gmail.
   - Prérequis : Créer un projet gratuit sur la [Google Cloud Console](https://console.cloud.google.com/), activer la **Gmail API**, créer un identifiant OAuth Client ID (Application de bureau) et télécharger le fichier `credentials.json` à la racine.
2. **Serveur SMTP (Alternative à Gmail OAuth) :**
   - Utilisation : Envoi via un compte e-mail classique avec mot de passe d'application.
3. **Clé API Google Gemini ou OpenAI (Optionnelle) :**
   - Utilisation : Reformulation avancée par LLM si souhaitée en complément du moteur de templates natif.
