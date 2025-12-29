"""
Configuration de la base de données SQLite avec SQLAlchemy.

Ce fichier gère la connexion à la base de données et fournit
les sessions pour interagir avec la BDD.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.config import settings
from app.models import Base


# Création de l'engine SQLAlchemy
# check_same_thread=False est nécessaire pour SQLite avec FastAPI
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
    echo=False  # Mettre à True pour voir les requêtes SQL (debug)
)

# Factory pour créer des sessions de base de données
# autocommit=False: Les transactions doivent être commitées manuellement
# autoflush=False: Le flush n'est pas automatique
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """
    Initialise la base de données en créant toutes les tables.

    Cette fonction doit être appelée au démarrage de l'application.
    Elle crée toutes les tables définies dans models.py si elles n'existent pas.
    """
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données initialisée avec succès")


def get_db() -> Generator[Session, None, None]:
    """
    Générateur de session de base de données pour FastAPI.

    Utilisé comme dépendance dans les endpoints FastAPI pour obtenir
    une session de base de données. La session est automatiquement
    fermée après utilisation.

    Yields:
        Session: Session SQLAlchemy active

    Example:
        @app.get("/items/")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
