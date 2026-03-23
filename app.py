"""
API REST complète avec Flask et Flask-RESTX
Ressource: Articles
"""

import os
from flask import Flask, request
from flask_restx import Api, Resource, fields, reqparse
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Configuration de l'application
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///articles.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SWAGGER_UI_DOC_EXPANSION'] = 'list'
app.config['RESTX_MASK_SWAGGER'] = False

# Initialisation des extensions
db = SQLAlchemy(app)
api = Api(app, 
          version='1.0', 
          title='Articles API', 
          description='API de gestion d\'articles',
          doc='/docs')

# ==================== MODÈLE SQLALCHEMY ====================

class Article(db.Model):
    """Modèle Article pour SQLAlchemy"""
    __tablename__ = 'articles'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False, default='General')
    tags = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convertit l'objet Article en dictionnaire"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'author': self.author,
            'category': self.category,
            'tags': self.tags.split(',') if self.tags else [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Article {self.title}>'

# ==================== SCHÉMAS SWAGGER ====================

# Modèle pour la création d'article
article_input_model = api.model('ArticleInput', {
    'title': fields.String(required=True, description='Titre de l\'article', example='Introduction à Flask'),
    'content': fields.String(required=True, description='Contenu de l\'article', example='Flask est un micro-framework Python...'),
    'author': fields.String(required=True, description='Auteur de l\'article', example='John Doe'),
    'category': fields.String(required=False, description='Catégorie de l\'article', example='Technologie'),
    'tags': fields.String(required=False, description='Tags séparés par des virgules', example='Python,Flask,API')
})

# Modèle pour la mise à jour d'article (tous les champs optionnels)
article_update_model = api.model('ArticleUpdate', {
    'title': fields.String(required=False, description='Titre de l\'article'),
    'content': fields.String(required=False, description='Contenu de l\'article'),
    'author': fields.String(required=False, description='Auteur de l\'article'),
    'category': fields.String(required=False, description='Catégorie de l\'article'),
    'tags': fields.String(required=False, description='Tags séparés par des virgules')
})

# Modèle pour la réponse article
article_output_model = api.model('ArticleOutput', {
    'id': fields.Integer(description='ID de l\'article'),
    'title': fields.String(description='Titre de l\'article'),
    'content': fields.String(description='Contenu de l\'article'),
    'author': fields.String(description='Auteur de l\'article'),
    'category': fields.String(description='Catégorie de l\'article'),
    'tags': fields.List(fields.String, description='Liste des tags'),
    'created_at': fields.String(description='Date de création'),
    'updated_at': fields.String(description='Date de modification')
})

# Modèle pour les messages d'erreur/succès
message_model = api.model('Message', {
    'message': fields.String(description='Message de réponse'),
    'status': fields.String(description='Statut de la réponse'),
    'data': fields.Raw(description='Données supplémentaires', required=False)
})

# ==================== PARSERS ====================

# Parser pour les filtres sur la liste des articles
filter_parser = reqparse.RequestParser()
filter_parser.add_argument('category', type=str, help='Filtrer par catégorie', location='args')
filter_parser.add_argument('author', type=str, help='Filtrer par auteur', location='args')
filter_parser.add_argument('limit', type=int, default=100, help='Limiter le nombre de résultats', location='args')
filter_parser.add_argument('offset', type=int, default=0, help='Décalage pour la pagination', location='args')

# Parser pour la recherche
search_parser = reqparse.RequestParser()
search_parser.add_argument('query', type=str, required=True, help='Terme de recherche', location='args')

# ==================== RESSOURCES ====================

@api.route('/api/articles')
class ArticleListResource(Resource):
    """Ressource pour la liste des articles"""
    
    @api.expect(filter_parser)
    @api.marshal_list_with(article_output_model, code=200)
    @api.doc(description='Récupérer la liste de tous les articles avec filtres optionnels')
    def get(self):
        """Lister tous les articles avec filtres optionnels"""
        try:
            args = filter_parser.parse_args()
            
            # Construire la requête de base
            query = Article.query
            
            # Appliquer les filtres
            if args['category']:
                query = query.filter_by(category=args['category'])
            
            if args['author']:
                query = query.filter_by(author=args['author'])
            
            # Appliquer la pagination
            articles = query.offset(args['offset']).limit(args['limit']).all()
            
            return articles, 200
            
        except Exception as e:
            return {'message': 'Erreur lors de la récupération des articles', 'error': str(e)}, 500
    
    @api.expect(article_input_model, validate=True)
    @api.marshal_with(article_output_model, code=201)
    @api.response(400, 'Bad Request', message_model)
    @api.response(500, 'Internal Server Error', message_model)
    @api.doc(description='Créer un nouvel article')
    def post(self):
        """Créer un nouvel article"""
        try:
            data = request.get_json()
            
            # Validation manuelle supplémentaire
            if not data.get('title') or not data.get('title').strip():
                api.abort(400, message='Le titre est obligatoire')
            
            if not data.get('content') or not data.get('content').strip():
                api.abort(400, message='Le contenu est obligatoire')
            
            if not data.get('author') or not data.get('author').strip():
                api.abort(400, message='L\'auteur est obligatoire')
            
            # Créer l'article
            article = Article(
                title=data['title'].strip(),
                content=data['content'].strip(),
                author=data['author'].strip(),
                category=data.get('category', 'General').strip(),
                tags=data.get('tags', '').strip()
            )
            
            db.session.add(article)
            db.session.commit()
            
            return article, 201
            
        except Exception as e:
            db.session.rollback()
            return {'message': 'Erreur lors de la création de l\'article', 'error': str(e)}, 500


@api.route('/api/articles/search')
class ArticleSearchResource(Resource):
    """Ressource pour la recherche d'articles"""
    
    @api.expect(search_parser)
    @api.marshal_list_with(article_output_model, code=200)
    @api.response(400, 'Bad Request', message_model)
    @api.doc(description='Rechercher des articles par mot-clé dans le titre, le contenu, l\'auteur ou les tags')
    def get(self):
        """Rechercher des articles par mot-clé"""
        try:
            args = search_parser.parse_args()
            query_term = args['query']
            
            if not query_term or not query_term.strip():
                return [], 200
            
            # Recherche dans plusieurs champs
            search_pattern = f"%{query_term}%"
            articles = Article.query.filter(
                db.or_(
                    Article.title.ilike(search_pattern),
                    Article.content.ilike(search_pattern),
                    Article.author.ilike(search_pattern),
                    Article.tags.ilike(search_pattern)
                )
            ).all()
            
            return articles, 200
            
        except Exception as e:
            return {'message': 'Erreur lors de la recherche', 'error': str(e)}, 500


@api.route('/api/articles/<int:article_id>')
@api.response(404, 'Article non trouvé', message_model)
class ArticleResource(Resource):
    """Ressource pour un article spécifique"""
    
    def get_article_or_404(self, article_id):
        """Récupère un article ou renvoie 404"""
        article = Article.query.get(article_id)
        if not article:
            api.abort(404, message=f'Article avec ID {article_id} non trouvé')
        return article
    
    @api.marshal_with(article_output_model, code=200)
    @api.doc(description='Récupérer un article par son ID')
    def get(self, article_id):
        """Lire un article par ID"""
        try:
            article = self.get_article_or_404(article_id)
            return article, 200
            
        except Exception as e:
            if hasattr(e, 'code') and e.code == 404:
                raise e
            return {'message': 'Erreur lors de la récupération de l\'article', 'error': str(e)}, 500
    
    @api.expect(article_update_model, validate=True)
    @api.marshal_with(article_output_model, code=200)
    @api.doc(description='Modifier un article existant')
    def put(self, article_id):
        """Modifier un article par ID"""
        try:
            article = self.get_article_or_404(article_id)
            data = request.get_json()
            
            # Mettre à jour les champs fournis
            if 'title' in data and data['title']:
                article.title = data['title'].strip()
            
            if 'content' in data and data['content']:
                article.content = data['content'].strip()
            
            if 'author' in data and data['author']:
                article.author = data['author'].strip()
            
            if 'category' in data:
                article.category = data['category'].strip() if data['category'] else 'General'
            
            if 'tags' in data:
                article.tags = data['tags'].strip() if data['tags'] else ''
            
            db.session.commit()
            return article, 200
            
        except Exception as e:
            db.session.rollback()
            if hasattr(e, 'code') and e.code == 404:
                raise e
            return {'message': 'Erreur lors de la modification de l\'article', 'error': str(e)}, 500
    
    @api.response(200, 'Article supprimé avec succès', message_model)
    @api.doc(description='Supprimer un article')
    def delete(self, article_id):
        """Supprimer un article par ID"""
        try:
            article = self.get_article_or_404(article_id)
            db.session.delete(article)
            db.session.commit()
            
            return {'message': f'Article {article_id} supprimé avec succès', 'status': 'success'}, 200
            
        except Exception as e:
            db.session.rollback()
            if hasattr(e, 'code') and e.code == 404:
                raise e
            return {'message': 'Erreur lors de la suppression de l\'article', 'error': str(e)}, 500


# ==================== PAGE D'ACCUEIL ====================

@app.route('/')
def index():
    """Page d'accueil"""
    return {
        'name': 'Articles API',
        'version': '1.0',
        'description': 'API REST pour la gestion d\'articles',
        'documentation': '/docs',
        'endpoints': {
            'GET /': 'Page d\'accueil',
            'GET /docs': 'Documentation Swagger UI',
            'POST /api/articles': 'Créer un article',
            'GET /api/articles': 'Lister les articles (filtres: category, author, limit, offset)',
            'GET /api/articles/search': 'Rechercher par mot-clé (?query=texte)',
            'GET /api/articles/{id}': 'Lire un article par ID',
            'PUT /api/articles/{id}': 'Modifier un article',
            'DELETE /api/articles/{id}': 'Supprimer un article'
        }
    }


# ==================== INITIALISATION ====================

def create_tables():
    """Crée les tables de la base de données"""
    with app.app_context():
        db.create_all()
        print("✅ Base de données initialisée avec succès")


if __name__ == '__main__':
    # Créer les tables au démarrage
    create_tables()
    
    # Démarrer l'application
    app.run(debug=True, host='0.0.0.0', port=5000)