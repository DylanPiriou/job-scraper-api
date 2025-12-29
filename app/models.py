"""
Modèles de base de données SQLAlchemy.

Ce fichier définit la structure de la table 'jobs' dans la base de données.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Index
from sqlalchemy.ext.declarative import declarative_base

# Base pour tous les modèles SQLAlchemy
Base = declarative_base()


class Job(Base):
    """
    Modèle représentant une offre d'emploi dans la base de données.

    Attributes:
        id: Identifiant unique auto-incrémenté
        job_title: Titre du poste
        company_name: Nom de l'entreprise
        location: Localisation du poste (ex: "Anywhere", "USAOnly")
        job_type: Type d'emploi (Full-Time, Contract, Part-Time)
        category: Catégorie (Programming, Design, Marketing, etc.)
        salary_range: Fourchette de salaire si disponible
        posted_date: Date de publication relative (ex: "3d", "New")
        job_url: URL complète vers l'offre (unique pour éviter doublons)
        description_snippet: Extrait de la description de l'offre
        is_featured: Indique si l'offre est mise en avant
        scraped_at: Date et heure du scraping
        created_at: Date de création de l'enregistrement
    """

    __tablename__ = "jobs"

    # Clé primaire
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Informations principales
    job_title = Column(String(500), nullable=False, index=True)
    company_name = Column(String(200), nullable=False, index=True)
    location = Column(String(200), nullable=True)
    job_type = Column(String(50), nullable=True)
    category = Column(String(100), nullable=True, index=True)

    # Informations supplémentaires
    salary_range = Column(String(100), nullable=True)
    posted_date = Column(String(50), nullable=True)
    job_url = Column(String(1000), nullable=False, unique=True)  # Unique pour éviter doublons
    description_snippet = Column(Text, nullable=True)
    is_featured = Column(Boolean, default=False)

    # Métadonnées temporelles
    scraped_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        """Représentation string pour le débogage."""
        return f"<Job(id={self.id}, title='{self.job_title}', company='{self.company_name}')>"


# Index composites pour optimiser les requêtes fréquentes
# Ces index améliorent les performances lors des recherches
Index("idx_category_posted", Job.category, Job.posted_date)
Index("idx_company_category", Job.company_name, Job.category)
