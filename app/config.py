"""
Configuration du projet utilisant Pydantic Settings.

Ce fichier charge les variables d'environnement depuis le fichier .env
et les rend disponibles dans toute l'application de manière type-safe.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Classe de configuration de l'application.

    Les valeurs sont automatiquement chargées depuis le fichier .env
    grâce à pydantic-settings.
    """

    # Configuration de la base de données
    database_url: str

    # Configuration de l'API
    api_title: str = "Job Scraper API"
    api_version: str = "1.0.0"
    api_prefix: str = "/api/v1"

    # Configuration du scraping
    scrape_delay_seconds: int = 2
    max_retries: int = 3
    user_agent: str = "JobScraperBot/1.0 (Educational Project)"

    # Configuration du serveur
    host: str = "0.0.0.0"
    port: int = 8000

    class Config:
        """Configuration de Pydantic Settings."""
        env_file = ".env"
        env_file_encoding = "utf-8"


# Instance globale des settings accessible partout dans l'app
settings = Settings()
