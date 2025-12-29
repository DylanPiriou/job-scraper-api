"""
Routes API pour les offres d'emploi.

Ce fichier définit tous les endpoints de l'API liés aux offres d'emploi.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database import get_db
from app.schemas import (
    JobResponse,
    JobListResponse,
    SearchResponse,
    ScrapeResponse,
    CategoryListResponse,
)
from app import crud
from app.scraper import scrape_category, get_available_categories

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crée le router pour les endpoints /jobs
router = APIRouter(
    prefix="/jobs",
    tags=["jobs"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", response_model=JobListResponse)
def list_jobs(
    skip: int = Query(0, ge=0, description="Nombre d'offres à ignorer"),
    limit: int = Query(50, ge=1, le=100, description="Nombre maximum d'offres à retourner"),
    db: Session = Depends(get_db),
):
    """
    Récupère une liste paginée de toutes les offres d'emploi.

    - **skip**: Nombre d'offres à ignorer (pour la pagination)
    - **limit**: Nombre maximum d'offres à retourner (max 100)
    """
    jobs, total = crud.get_jobs(db, skip=skip, limit=limit)

    return JobListResponse(
        total=total,
        skip=skip,
        limit=limit,
        jobs=jobs,
    )


@router.get("/search", response_model=SearchResponse)
def search_jobs(
    q: str = Query(..., min_length=1, description="Mots-clés de recherche"),
    skip: int = Query(0, ge=0, description="Nombre de résultats à ignorer"),
    limit: int = Query(50, ge=1, le=100, description="Nombre maximum de résultats"),
    db: Session = Depends(get_db),
):
    """
    Recherche des offres d'emploi par mots-clés.

    Cherche dans le titre, le nom de l'entreprise, la catégorie et la description.

    - **q**: Mots-clés à rechercher (requis)
    - **skip**: Nombre de résultats à ignorer
    - **limit**: Nombre maximum de résultats (max 100)
    """
    jobs, total = crud.search_jobs(db, query=q, skip=skip, limit=limit)

    return SearchResponse(
        query=q,
        total=total,
        skip=skip,
        limit=limit,
        jobs=jobs,
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
):
    """
    Récupère une offre d'emploi spécifique par son ID.

    - **job_id**: Identifiant unique de l'offre
    """
    job = crud.get_job_by_id(db, job_id=job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail=f"Offre d'emploi avec l'ID {job_id} introuvable",
        )

    return job


# Router séparé pour les endpoints hors /jobs
scrape_router = APIRouter(tags=["scraping"])


@scrape_router.post("/scrape", response_model=ScrapeResponse)
def scrape_jobs(
    category: str = Query("programming", description="Catégorie à scraper"),
    db: Session = Depends(get_db),
):
    """
    Déclenche le scraping d'une catégorie spécifique de We Work Remotely.

    Cette opération peut prendre quelques secondes car elle respecte
    les délais entre requêtes pour ne pas surcharger le site.

    - **category**: Catégorie à scraper (programming, design, marketing, etc.)
    """
    # Vérifie que la catégorie est valide
    available_categories = get_available_categories()
    if category not in available_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Catégorie invalide. Catégories disponibles: {', '.join(available_categories)}",
        )

    try:
        logger.info(f"🚀 Début du scraping de la catégorie '{category}'")

        # Scrappe la catégorie
        jobs_data = scrape_category(category)

        # Compte les nouvelles offres et les doublons
        jobs_new = 0
        jobs_duplicate = 0

        # Insère les offres dans la base de données
        for job_data in jobs_data:
            _, is_new = crud.create_job(db, job_data)
            if is_new:
                jobs_new += 1
            else:
                jobs_duplicate += 1

        logger.info(
            f"✅ Scraping terminé: {jobs_new} nouvelles offres, "
            f"{jobs_duplicate} doublons ignorés"
        )

        return ScrapeResponse(
            status="success",
            message=f"Scraping de la catégorie '{category}' terminé avec succès",
            category=category,
            jobs_scraped=len(jobs_data),
            jobs_new=jobs_new,
            jobs_duplicate=jobs_duplicate,
        )

    except ValueError as e:
        # Erreur de validation (catégorie invalide)
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        # Erreur inattendue
        logger.error(f"❌ Erreur lors du scraping: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du scraping: {str(e)}",
        )


@scrape_router.get("/categories", response_model=CategoryListResponse)
def get_categories(db: Session = Depends(get_db)):
    """
    Récupère la liste de toutes les catégories d'offres disponibles dans la BDD.

    Retourne uniquement les catégories qui ont au moins une offre.
    """
    categories = crud.get_categories(db)

    return CategoryListResponse(
        total=len(categories),
        categories=categories,
    )


@scrape_router.get("/categories/available", response_model=CategoryListResponse)
def get_available_scrape_categories():
    """
    Récupère la liste des catégories disponibles pour le scraping.

    Ces catégories peuvent être utilisées avec l'endpoint POST /scrape.
    """
    categories = get_available_categories()

    return CategoryListResponse(
        total=len(categories),
        categories=categories,
    )
