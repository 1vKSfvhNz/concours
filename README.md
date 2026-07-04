================================================================================
                    📚 CONCOURS - PLATEFORME DE PRÉPARATION AUX CONCOURS
                    Version 1.0.0
================================================================================

📖 À PROPOS
================================================================================

Concours est une plateforme complète de préparation aux concours et examens.
Elle permet aux utilisateurs de :

   📖 Consulter des cours et des annales
   📝 Passer des examens et tests en ligne
   📊 Suivre leur progression
   🏆 Accéder à des concours par type et cycle
   💳 Gérer leurs abonnements

La plateforme est conçue pour les étudiants, les candidats aux concours et
les professionnels souhaitant se former et s'évaluer.

================================================================================
🏗️ ARCHITECTURE
================================================================================

+-------------------------------------------------------------+
|                     Application Mobile                      |
|                   (Capacitor + Android)                    |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                          Frontend                           |
|                    (SvelteKit + Tailwind)                   |
|                          Port 5173                         |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                         API Gateway                         |
|                     (FastAPI + Uvicorn)                    |
|                          Port 8000                         |
+-------------------------------------------------------------+
                              |
          +-------------------+-------------------+
          v                   v                   v
+-----------------+ +-----------------+ +-----------------+
|   PostgreSQL    | |      SMTP       | |   File Storage  |
|   (Base de      | |   (Emails)      | |   (Images,      |
|    données)     | |                 | |    PDF, CSV)    |
+-----------------+ +-----------------+ +-----------------+

================================================================================
🛠️ TECHNOLOGIES
================================================================================

| Composant       | Technologie     | Version |
|-----------------|-----------------|---------|
| Backend         | FastAPI         | 0.100+  |
| ORM             | SQLAlchemy (async) | 2.0+  |
| Migrations      | Alembic         | 1.18+   |
| Validation      | Pydantic        | 2.0+    |
| Auth            | JWT (PyJWT)     | 2.13+   |
| Database        | PostgreSQL      | 15+     |
| Frontend        | SvelteKit       | 2.0+    |
| Styling         | TailwindCSS     | 3.0+    |
| Mobile          | Capacitor       | -       |
| Emails          | SMTP            | -       |

================================================================================
🚀 INSTALLATION
================================================================================

BACKEND

# Aller dans le dossier Backend
cd Backend

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate (Windows)

# Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos configurations

# Appliquer les migrations
alembic upgrade head

# Démarrer le serveur
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

FRONTEND

# Aller dans le dossier Frontend
cd Frontend

# Installer les dépendances
npm install

# Démarrer en développement
npm run dev -- --open

# Construire pour production
npm run build
npm run preview

APPLICATION MOBILE (ANDROID)

# Dans le dossier Frontend
npm run build
npx cap sync
npx cap open android

================================================================================
🔐 AUTHENTIFICATION
================================================================================

L'application utilise un système d'authentification par code à 6 chiffres.

ENDPOINTS D'AUTHENTIFICATION :
   POST /api/v1/auth/request-registration-code   - Demander un code
   POST /api/v1/auth/resend-email-code           - Renvoyer le code
   POST /api/v1/auth/register                    - S'inscrire
   POST /api/v1/auth/login                       - Se connecter
   POST /api/v1/auth/refresh-token               - Rafraîchir le token
   POST /api/v1/auth/request-password-reset      - Demander réinitialisation
   POST /api/v1/auth/reset-password              - Réinitialiser le code

================================================================================
📚 DOCUMENTATION API
================================================================================

   🔵 Swagger UI  : http://localhost:8000/docs
   🔴 ReDoc      : http://localhost:8000/redoc

================================================================================
📁 STRUCTURE DU PROJET
================================================================================

concours/
+-- Backend/
|   +-- app/
|   |   +-- api/                 # Routes API
|   |   |   +-- v1/
|   |   |       +-- __init__.py
|   |   |       +-- auth.py      # Authentification
|   |   |       +-- concours.py  # Concours
|   |   |       +-- cours.py     # Cours
|   |   |       +-- examen.py    # Examens
|   |   |       +-- examen_public.py # Examens publics
|   |   |       +-- payment.py   # Paiements
|   |   |       +-- progression.py # Progression
|   |   |       +-- question.py  # Questions
|   |   |       +-- users.py     # Utilisateurs
|   |   +-- core/                # Configuration
|   |   +-- enums/               # Énumérations
|   |   +-- models/              # Modèles SQLAlchemy
|   |   |   +-- CSV/             # Données CSV
|   |   |   +-- sql/             # Scripts SQL
|   |   +-- schemas/             # Schémas Pydantic
|   |   +-- services/            # Services métier
|   |   +-- static/              # Fichiers statiques
|   |   +-- templates/           # Templates HTML
|   |   +-- logs/                # Logs
|   +-- requirements.txt
|   +-- .env.example
+-- Frontend/
|   +-- src/
|   |   +-- lib/
|   |   |   +-- components/      # Composants Svelte
|   |   |   +-- services/        # Services API
|   |   |   +-- stores/          # Stores Svelte
|   |   |   +-- types/           # Types TypeScript
|   |   |   +-- utils/           # Utilitaires
|   |   +-- routes/              # Routes SvelteKit
|   |       +-- auth/
|   |       +-- cours/
|   |       +-- examen/
|   |       +-- payment/
|   |       +-- progression/
|   |       +-- tests/
|   +-- android/                 # Application Android
|   +-- static/
|   +-- package.json
+-- pdf/                         # Fichiers PDF
+-- .gitignore
+-- description.txt
+-- README.md

================================================================================
📊 FONCTIONNALITÉS
================================================================================

📚 CONCOURS
   - Liste des concours par type et cycle
   - Filtrage par année
   - Sessions de concours
   - Statistiques publiques

📖 COURS
   - Cours par matière et niveau
   - Parcours d'apprentissage
   - Recommandations personnalisées
   - Progression en temps réel

📝 EXAMENS
   - Génération d'examens aléatoires
   - Correction automatique
   - Historique des examens
   - Statistiques détaillées
   - Mode démo (public)

❓ QUESTIONS
   - QCM avec réponses
   - Filtrage par matière, niveau
   - Tags et suggestions
   - Réponses avec correction

📱 APPLICATION MOBILE
   - Version Android (Capacitor)
   - Interface responsive

================================================================================
📧 CONTACT
================================================================================

   🌐 Projet : https://github.com/1vKSfvhNz/concours
   📧 Email : concoursdirectetpro2025@gmail.com

================================================================================
🏢 À PROPOS DE L'AUTEUR
================================================================================

   BELEMSOBGO Ozias Kévin Jaïrus Noomwende - Développeur Full Stack
   Spécialisé en : FastAPI, SvelteKit, PostgreSQL, Docker
   Expérience : Développement d'applications web et mobiles
   Passion : Éducation et technologies

================================================================================
                    📚 CONCOURS - © 2025 Tous droits réservés
================================================================================