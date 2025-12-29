# Job Scraper API

Une API REST professionnelle construite avec FastAPI pour scraper et rechercher des offres d'emploi depuis RemoteOK.

## Fonctionnalités

- **Scraping éthique** d'offres d'emploi depuis RemoteOK (via API JSON publique)
- **Stockage** dans une base de données SQLite
- **API REST** avec documentation auto-générée (Swagger)
- **Recherche** par mots-clés dans les offres
- **Pagination** des résultats
- **Filtrage** par catégorie
- **Détection automatique** des doublons
- **Informations de salaire** quand disponibles

## Technologies Utilisées

- **FastAPI**: Framework web moderne et rapide
- **SQLAlchemy**: ORM pour la base de données
- **SQLite**: Base de données légère et sans configuration
- **Requests**: Récupération de données depuis l'API
- **Pydantic**: Validation des données
- **Uvicorn**: Serveur ASGI

## Installation

### Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le projet** (ou télécharger les fichiers)

```bash
cd job-scraper-api
```

2. **Créer un environnement virtuel**

```bash
python -m venv .venv
```

3. **Activer l'environnement virtuel**

Sur Mac/Linux:
```bash
source .venv/bin/activate
```

Sur Windows:
```bash
.venv\Scripts\activate
```

4. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

5. **Configurer les variables d'environnement** (optionnel)

Le fichier `.env` est déjà créé avec des valeurs par défaut. Vous pouvez le modifier si nécessaire.

## Utilisation

### Démarrer le serveur

```bash
uvicorn app.main:app --reload
```

L'API sera accessible sur: http://localhost:8000

### Documentation interactive

Une fois le serveur démarré, accédez à:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Ces interfaces permettent de tester tous les endpoints directement depuis le navigateur.

### Exemples d'utilisation

#### 1. Vérifier que l'API fonctionne

```bash
curl http://localhost:8000/
```

#### 2. Déclencher le scraping d'une catégorie

```bash
curl -X POST "http://localhost:8000/api/v1/scrape?category=programming"
```

Catégories disponibles:
- `programming`
- `design`
- `marketing`
- `sales`
- `customer-support`
- `product`

#### 3. Récupérer toutes les offres (avec pagination)

```bash
curl "http://localhost:8000/api/v1/jobs/?skip=0&limit=10"
```

#### 4. Rechercher des offres par mots-clés

```bash
curl "http://localhost:8000/api/v1/jobs/search?q=python&limit=10"
```

#### 5. Récupérer une offre spécifique par ID

```bash
curl http://localhost:8000/api/v1/jobs/1
```

#### 6. Lister les catégories disponibles

```bash
curl http://localhost:8000/api/v1/categories
```

## Structure du Projet

```
job-scraper-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # Point d'entrée FastAPI
│   ├── config.py            # Configuration de l'application
│   ├── database.py          # Connexion SQLite + SQLAlchemy
│   ├── models.py            # Modèles de base de données
│   ├── schemas.py           # Schémas Pydantic (validation)
│   ├── crud.py              # Opérations base de données
│   ├── scraper.py           # Logique de scraping
│   └── routers/
│       ├── __init__.py
│       └── jobs.py          # Endpoints API
├── tests/
│   ├── __init__.py
│   └── test_api.py          # Tests unitaires
├── .env                     # Variables d'environnement
├── .env.example             # Template de configuration
├── .gitignore
├── requirements.txt         # Dépendances Python
├── README.md                # Documentation
└── job_scraper.db          # Base SQLite (créée automatiquement)
```

## Endpoints API

### Endpoints Principaux

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/` | Page d'accueil de l'API |
| `GET` | `/health` | Vérification de santé de l'API |
| `GET` | `/api/v1/jobs/` | Liste paginée des offres |
| `GET` | `/api/v1/jobs/{id}` | Détails d'une offre spécifique |
| `GET` | `/api/v1/jobs/search` | Recherche par mots-clés |
| `POST` | `/api/v1/scrape` | Déclencher le scraping |
| `GET` | `/api/v1/categories` | Liste des catégories en BDD |
| `GET` | `/api/v1/categories/available` | Catégories disponibles pour scraping |

### Paramètres de Pagination

- `skip`: Nombre d'offres à ignorer (défaut: 0)
- `limit`: Nombre maximum d'offres à retourner (défaut: 50, max: 100)

### Exemple de Réponse

```json
{
  "total": 150,
  "skip": 0,
  "limit": 50,
  "jobs": [
    {
      "id": 1,
      "job_title": "Senior Python Developer",
      "company_name": "TechCorp",
      "location": "Anywhere",
      "job_type": "Remote",
      "category": "Programming",
      "salary_range": null,
      "posted_date": "2d",
      "job_url": "https://weworkremotely.com/...",
      "description_snippet": null,
      "is_featured": true,
      "scraped_at": "2025-12-29T10:30:00",
      "created_at": "2025-12-29T10:30:00"
    }
  ]
}
```

## Tests

Lancer les tests unitaires:

```bash
pytest tests/ -v
```

## Bonnes Pratiques de Scraping

Cette API respecte les bonnes pratiques de web scraping:

- ✅ **Délai entre requêtes**: 2 secondes par défaut (configurable)
- ✅ **User-Agent identifiable**: Pour se présenter au site
- ✅ **Retry logic**: Jusqu'à 3 tentatives en cas d'erreur réseau
- ✅ **Gestion d'erreurs**: Logging détaillé des problèmes
- ✅ **Détection de doublons**: Via l'URL unique de chaque offre
- ✅ **Respect du site**: Pas de surcharge du serveur

## Configuration

Modifiez le fichier [.env](.env) pour personnaliser:

```env
# Délai entre les requêtes (en secondes)
SCRAPE_DELAY_SECONDS=2

# Nombre maximum de tentatives en cas d'erreur
MAX_RETRIES=3

# User-Agent pour identifier le scraper
USER_AGENT=JobScraperBot/1.0 (Educational Project)
```

## Troubleshooting

### Erreur: "Module not found"

Vérifiez que vous avez bien activé l'environnement virtuel:

```bash
source .venv/bin/activate  # Mac/Linux
# ou
.venv\Scripts\activate     # Windows
```

### Erreur: "Port already in use"

Un autre processus utilise le port 8000. Utilisez un autre port:

```bash
uvicorn app.main:app --reload --port 8001
```

### Pas d'offres retournées

Lancez d'abord le scraping pour peupler la base de données:

```bash
curl -X POST "http://localhost:8000/api/v1/scrape?category=programming"
```

### Erreur lors du scraping

Vérifiez votre connexion internet et réessayez. Le système fera automatiquement 3 tentatives.

## Améliorations Futures

- [ ] Scraping planifié automatique (toutes les 24h)
- [ ] Authentification API (JWT)
- [ ] Filtres avancés (salaire, localisation, type)
- [ ] Full-text search avec SQLite FTS5
- [ ] Frontend web pour visualiser les offres
- [ ] Export des résultats (CSV, JSON)
- [ ] Notifications par email pour nouvelles offres
- [ ] Support PostgreSQL pour production

## Licence

Projet éducatif - Libre d'utilisation pour l'apprentissage.

## Auteur

Créé pour apprendre Python, FastAPI et le web scraping.

## Ressources

- [Documentation FastAPI](https://fastapi.tiangolo.com/)
- [Documentation SQLAlchemy](https://docs.sqlalchemy.org/)
- [Documentation BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [We Work Remotely](https://weworkremotely.com/)

---

**Note**: Ce projet est à but éducatif. Respectez toujours les conditions d'utilisation des sites que vous scrapez.
