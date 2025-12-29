"""
Opérations CRUD (Create, Read, Update, Delete) pour la base de données.

Ce fichier contient toutes les fonctions pour interagir avec la base de données.
Séparer la logique de BDD de l'API permet un code plus propre et testable.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError

from app.models import Job
from app.schemas import JobCreate
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_jobs(db: Session, skip: int = 0, limit: int = 50) -> tuple[List[Job], int]:
    """
    Récupère une liste paginée d'offres d'emploi.

    Args:
        db: Session de base de données
        skip: Nombre d'offres à ignorer (pour la pagination)
        limit: Nombre maximum d'offres à retourner

    Returns:
        Tuple contenant:
        - Liste des offres d'emploi
        - Nombre total d'offres dans la BDD
    """
    total = db.query(func.count(Job.id)).scalar()
    jobs = db.query(Job).order_by(Job.scraped_at.desc()).offset(skip).limit(limit).all()
    return jobs, total


def get_job_by_id(db: Session, job_id: int) -> Optional[Job]:
    """
    Récupère une offre d'emploi par son ID.

    Args:
        db: Session de base de données
        job_id: Identifiant de l'offre

    Returns:
        L'offre d'emploi si trouvée, None sinon
    """
    return db.query(Job).filter(Job.id == job_id).first()


def search_jobs(db: Session, query: str, skip: int = 0, limit: int = 50) -> tuple[List[Job], int]:
    """
    Recherche des offres d'emploi par mots-clés.

    Cherche dans le titre du poste, le nom de l'entreprise et la catégorie.
    La recherche est insensible à la casse.

    Args:
        db: Session de base de données
        query: Mots-clés à rechercher
        skip: Nombre d'offres à ignorer (pagination)
        limit: Nombre maximum d'offres à retourner

    Returns:
        Tuple contenant:
        - Liste des offres correspondantes
        - Nombre total de résultats
    """
    # Pattern de recherche (insensible à la casse)
    search_pattern = f"%{query}%"

    # Requête qui cherche dans plusieurs colonnes
    query_filter = or_(
        Job.job_title.ilike(search_pattern),
        Job.company_name.ilike(search_pattern),
        Job.category.ilike(search_pattern),
        Job.description_snippet.ilike(search_pattern)
    )

    # Compte total des résultats
    total = db.query(func.count(Job.id)).filter(query_filter).scalar()

    # Récupère les résultats paginés
    jobs = (
        db.query(Job)
        .filter(query_filter)
        .order_by(Job.scraped_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return jobs, total


def get_jobs_by_category(db: Session, category: str, skip: int = 0, limit: int = 50) -> tuple[List[Job], int]:
    """
    Récupère les offres d'une catégorie spécifique.

    Args:
        db: Session de base de données
        category: Nom de la catégorie
        skip: Nombre d'offres à ignorer
        limit: Nombre maximum d'offres à retourner

    Returns:
        Tuple contenant:
        - Liste des offres de cette catégorie
        - Nombre total d'offres dans cette catégorie
    """
    # Recherche insensible à la casse
    total = db.query(func.count(Job.id)).filter(Job.category.ilike(category)).scalar()
    jobs = (
        db.query(Job)
        .filter(Job.category.ilike(category))
        .order_by(Job.scraped_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return jobs, total


def create_job(db: Session, job_data: dict) -> tuple[Optional[Job], bool]:
    """
    Crée une nouvelle offre d'emploi dans la base de données.

    Gère automatiquement les doublons en vérifiant l'URL.
    Si une offre avec la même URL existe déjà, elle n'est pas créée.

    Args:
        db: Session de base de données
        job_data: Dictionnaire contenant les données de l'offre

    Returns:
        Tuple contenant:
        - L'offre créée (ou None si doublon)
        - Boolean indiquant si c'est une nouvelle offre (True) ou un doublon (False)
    """
    try:
        # Crée un nouvel objet Job
        new_job = Job(**job_data)

        # Ajoute à la session et commit
        db.add(new_job)
        db.commit()
        db.refresh(new_job)

        logger.info(f"✅ Nouvelle offre créée: {new_job.job_title} chez {new_job.company_name}")
        return new_job, True

    except IntegrityError:
        # L'URL existe déjà (contrainte unique violée)
        db.rollback()
        logger.warning(f"⚠️ Doublon ignoré: {job_data.get('job_url')}")
        return None, False


def get_categories(db: Session) -> List[str]:
    """
    Récupère la liste de toutes les catégories distinctes.

    Returns:
        Liste des noms de catégories (sans doublons, triées)
    """
    # Récupère les catégories uniques, non nulles, et les trie
    categories = (
        db.query(Job.category)
        .filter(Job.category.isnot(None))
        .distinct()
        .order_by(Job.category)
        .all()
    )

    # Extrait juste les noms (categories est une liste de tuples)
    return [cat[0] for cat in categories if cat[0]]


def get_job_by_url(db: Session, url: str) -> Optional[Job]:
    """
    Récupère une offre d'emploi par son URL.

    Utile pour vérifier si une offre existe déjà avant de la scraper.

    Args:
        db: Session de base de données
        url: URL de l'offre

    Returns:
        L'offre si trouvée, None sinon
    """
    return db.query(Job).filter(Job.job_url == url).first()


def count_jobs(db: Session) -> int:
    """
    Compte le nombre total d'offres dans la base de données.

    Args:
        db: Session de base de données

    Returns:
        Nombre total d'offres
    """
    return db.query(func.count(Job.id)).scalar()
