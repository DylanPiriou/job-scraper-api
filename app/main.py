"""
Application principale FastAPI pour le Job Scraper API.

Ce fichier est le point d'entrée de l'application. Il configure FastAPI,
initialise la base de données et inclut tous les routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.config import settings
from app.database import init_db
from app.routers import jobs

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Crée l'application FastAPI
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="""
    API de scraping d'offres d'emploi depuis RemoteOK.

    ## Fonctionnalités

    * **Liste des offres**: Récupérer toutes les offres avec pagination
    * **Recherche**: Chercher des offres par mots-clés
    * **Scraping**: Récupérer les offres depuis l'API RemoteOK
    * **Catégories**: Lister les catégories disponibles
    * **Informations détaillées**: Salaires, localisations, dates de publication

    ## Catégories disponibles

    * Programming
    * Design
    * Marketing
    * Sales
    * Customer Support
    * Product

    ## Utilisation

    1. Lancez le scraping avec `POST /api/v1/scrape?category=programming`
    2. Récupérez les offres avec `GET /api/v1/jobs/`
    3. Recherchez avec `GET /api/v1/jobs/search?q=python`

    ## Source des données

    Les offres sont récupérées depuis l'API publique de RemoteOK.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configuration CORS pour permettre les requêtes depuis un frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """
    Fonction exécutée au démarrage de l'application.

    Initialise la base de données en créant les tables si elles n'existent pas.
    """
    logger.info("🚀 Démarrage de l'application Job Scraper API")
    logger.info(f"📊 Version: {settings.api_version}")
    logger.info(f"🗄️ Database: {settings.database_url}")

    # Initialise la base de données
    init_db()

    logger.info("✅ Application prête à recevoir des requêtes")


@app.get("/", tags=["root"])
def read_root():
    """
    Endpoint racine pour vérifier que l'API fonctionne.

    Returns:
        Informations de base sur l'API
    """
    return {
        "message": "Bienvenue sur Job Scraper API",
        "version": settings.api_version,
        "docs": "/docs",
        "status": "running",
    }


@app.get("/health", tags=["root"])
def health_check():
    """
    Endpoint de santé pour vérifier que l'API est opérationnelle.

    Utile pour le monitoring et les load balancers.
    """
    return {
        "status": "healthy",
        "version": settings.api_version,
    }


# Inclusion des routers
# Le préfixe /api/v1 est ajouté à toutes les routes
app.include_router(jobs.router, prefix=settings.api_prefix)
app.include_router(jobs.scrape_router, prefix=settings.api_prefix)


if __name__ == "__main__":
    """
    Point d'entrée si le fichier est exécuté directement.

    En développement, utilisez plutôt:
    uvicorn app.main:app --reload
    """
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,  # Auto-reload en développement
        log_level="info",
    )
