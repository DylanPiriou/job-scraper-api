"""
Schémas Pydantic pour la validation des données API.

Ces classes définissent la structure des données échangées via l'API.
Pydantic assure la validation automatique des types et des contraintes.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl


class JobBase(BaseModel):
    """
    Schéma de base pour une offre d'emploi.
    Contient les champs communs à toutes les représentations.
    """
    job_title: str = Field(..., description="Titre du poste")
    company_name: str = Field(..., description="Nom de l'entreprise")
    location: Optional[str] = Field(None, description="Localisation")
    job_type: Optional[str] = Field(None, description="Type d'emploi (Full-Time, Contract, etc.)")
    category: Optional[str] = Field(None, description="Catégorie (Programming, Design, etc.)")
    salary_range: Optional[str] = Field(None, description="Fourchette de salaire")
    posted_date: Optional[str] = Field(None, description="Date de publication relative (ex: '3d', 'New')")
    job_url: str = Field(..., description="URL complète de l'offre")
    description_snippet: Optional[str] = Field(None, description="Extrait de la description")
    is_featured: bool = Field(default=False, description="Offre mise en avant")


class JobCreate(JobBase):
    """
    Schéma pour la création d'une nouvelle offre d'emploi.
    Hérite de JobBase avec validation supplémentaire si nécessaire.
    """
    pass


class JobResponse(JobBase):
    """
    Schéma de réponse pour une offre d'emploi.
    Inclut les champs générés automatiquement (id, dates).
    """
    id: int = Field(..., description="Identifiant unique de l'offre")
    scraped_at: datetime = Field(..., description="Date et heure du scraping")
    created_at: datetime = Field(..., description="Date de création dans la BDD")

    class Config:
        """Configuration Pydantic pour permettre l'ORM mode."""
        from_attributes = True  # Permet de créer depuis un objet SQLAlchemy


class JobListResponse(BaseModel):
    """
    Schéma de réponse pour une liste paginée d'offres d'emploi.
    """
    total: int = Field(..., description="Nombre total d'offres correspondantes")
    skip: int = Field(..., description="Nombre d'offres ignorées (pagination)")
    limit: int = Field(..., description="Nombre maximum d'offres retournées")
    jobs: List[JobResponse] = Field(..., description="Liste des offres d'emploi")


class SearchResponse(BaseModel):
    """
    Schéma de réponse pour une recherche par mots-clés.
    """
    query: str = Field(..., description="Termes de recherche utilisés")
    total: int = Field(..., description="Nombre de résultats trouvés")
    skip: int = Field(0, description="Nombre de résultats ignorés (pagination)")
    limit: int = Field(50, description="Nombre maximum de résultats retournés")
    jobs: List[JobResponse] = Field(..., description="Liste des offres trouvées")


class ScrapeResponse(BaseModel):
    """
    Schéma de réponse après une opération de scraping.
    """
    status: str = Field(..., description="Statut de l'opération (success, error)")
    message: str = Field(..., description="Message descriptif")
    category: str = Field(..., description="Catégorie scrapée")
    jobs_scraped: int = Field(..., description="Nombre d'offres scrapées")
    jobs_new: int = Field(..., description="Nombre de nouvelles offres ajoutées")
    jobs_duplicate: int = Field(..., description="Nombre de doublons ignorés")


class CategoryListResponse(BaseModel):
    """
    Schéma de réponse pour la liste des catégories.
    """
    total: int = Field(..., description="Nombre total de catégories")
    categories: List[str] = Field(..., description="Liste des catégories disponibles")
