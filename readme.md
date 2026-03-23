================================================================================
ARTICLES API
================================================================================

API REST pour la gestion d'articles developpee avec Flask et Flask-RESTX.

================================================================================
FONCTIONNALITES
================================================================================

- CRUD complet pour les articles
- Recherche par mot-cle
- Filtrage par categorie et auteur
- Pagination
- Documentation Swagger UI integree
- Validation des donnees
- Base de donnees SQLite
- Codes HTTP appropries
- Gestion des erreurs

================================================================================
INSTALLATION
================================================================================

1. Cloner le projet
   git clone <repository-url>
   cd articles-api

2. Creer un environnement virtuel
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows

3. Installer les dependances
   pip install -r requirements.txt

4. Lancer l'application
   python app.py

L'API sera disponible a l'adresse : http://localhost:5000

================================================================================
DOCUMENTATION
================================================================================

La documentation interactive Swagger UI est accessible a l'adresse :
http://localhost:5000/docs

================================================================================
ENDPOINTS
================================================================================

METHODE   ENDPOINT                    DESCRIPTION
-------------------------------------------------------------------------------
POST      /api/articles/              Creer un article
GET       /api/articles/              Lister tous les articles (avec filtres)
GET       /api/articles/search        Rechercher par mot-cle
GET       /api/articles/{id}          Lire un article par ID
PUT       /api/articles/{id}          Modifier un article
DELETE    /api/articles/{id}          Supprimer un article

================================================================================
FILTRES (GET /api/articles/)
================================================================================

PARAMETRE   TYPE      DESCRIPTION
-------------------------------------------------------------------------------
category    string    Filtrer par categorie
author      string    Filtrer par auteur
limit       integer   Nombre maximum de resultats (defaut: 100)
offset      integer   Decalage pour la pagination (defaut: 0)

================================================================================
RECHERCHE (GET /api/articles/search)
================================================================================

PARAMETRE   TYPE      DESCRIPTION
-------------------------------------------------------------------------------
query       string    Terme de recherche (titre, contenu, auteur, tags)

================================================================================
STRUCTURE D'UN ARTICLE
================================================================================

{
  "id": 1,
  "title": "Introduction a Flask",
  "content": "Flask est un micro-framework Python...",
  "author": "John Doe",
  "category": "Technologie",
  "tags": ["Python", "Flask", "API"],
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}

================================================================================
EXEMPLES D'UTILISATION
================================================================================

Creer un article
-------------------------------------------------------------------------------
curl -X POST http://localhost:5000/api/articles \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Mon premier article",
    "content": "Contenu de l'article",
    "author": "John Doe",
    "category": "Blog",
    "tags": "Python,Flask"
  }'

Lister les articles
-------------------------------------------------------------------------------
curl http://localhost:5000/api/articles
curl "http://localhost:5000/api/articles?category=Technologie"
curl "http://localhost:5000/api/articles?limit=10&offset=20"

Rechercher des articles
-------------------------------------------------------------------------------
curl "http://localhost:5000/api/articles/search?query=Flask"

Recuperer un article
-------------------------------------------------------------------------------
curl http://localhost:5000/api/articles/1

Modifier un article
-------------------------------------------------------------------------------
curl -X PUT http://localhost:5000/api/articles/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Nouveau titre",
    "category": "Mise a jour"
  }'

Supprimer un article
-------------------------------------------------------------------------------
curl -X DELETE http://localhost:5000/api/articles/1

================================================================================
CODES DE REPONSE
================================================================================

CODE    DESCRIPTION
-------------------------------------------------------------------------------
200     Succes (GET, PUT)
201     Cree avec succes (POST)
400     Requete invalide (donnees manquantes ou incorrectes)
404     Ressource non trouvee
500     Erreur serveur

================================================================================
BASE DE DONNEES
================================================================================

L'application utilise SQLite avec un fichier articles.db cree automatiquement au
demarrage. Aucune configuration supplementaire n'est necessaire.

================================================================================
STRUCTURE DU PROJET
================================================================================

articles-api/
├── app.py              # Code principal
├── requirements.txt    # Dependances Python
├── README.md          # Documentation
└── articles.db        # Base de donnees (creee automatiquement)

================================================================================
TECHNOLOGIES
================================================================================

- Flask 3.0.0
- Flask-RESTX 1.2.0
- Flask-SQLAlchemy 3.1.1
- SQLite