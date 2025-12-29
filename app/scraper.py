"""
Module de scraping pour We Work Remotely.

Ce fichier contient la logique pour extraire les offres d'emploi
depuis le site We Work Remotely de manière éthique et respectueuse.
"""

import time
import requests
import json
from typing import List, Dict, Optional
import logging
from datetime import datetime

from app.config import settings

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Mapping des catégories vers leurs URLs
# Utilise l'API JSON publique de RemoteOK (plus simple et fiable)
CATEGORY_URLS = {
    "programming": "https://remoteok.com/api",
    "design": "https://remoteok.com/api",
    "marketing": "https://remoteok.com/api",
    "sales": "https://remoteok.com/api",
    "customer-support": "https://remoteok.com/api",
    "product": "https://remoteok.com/api",
}

# Mapping des tags pour filtrer par catégorie
CATEGORY_TAGS = {
    "programming": "dev",
    "design": "design",
    "marketing": "marketing",
    "sales": "sales",
    "customer-support": "support",
    "product": "product",
}


def scrape_category(category: str = "programming") -> List[Dict[str, str]]:
    """
    Scrappe les offres d'emploi d'une catégorie spécifique depuis l'API RemoteOK.

    Args:
        category: Nom de la catégorie à scraper (par défaut: "programming")

    Returns:
        Liste de dictionnaires contenant les données des offres

    Raises:
        ValueError: Si la catégorie n'est pas valide
        requests.RequestException: Si la requête HTTP échoue
    """
    # Vérifie que la catégorie est valide
    if category not in CATEGORY_URLS:
        raise ValueError(
            f"Catégorie invalide: {category}. "
            f"Catégories disponibles: {', '.join(CATEGORY_URLS.keys())}"
        )

    url = CATEGORY_URLS[category]
    logger.info(f"🕷️ Début du scraping de la catégorie '{category}' depuis {url}")

    # Liste pour stocker toutes les offres trouvées
    jobs_data = []

    # Effectue la requête HTTP avec retry logic
    json_content = _fetch_page_with_retry(url)
    if not json_content:
        logger.error(f"❌ Impossible de récupérer le contenu de {url}")
        return jobs_data

    # Parse le JSON
    try:
        job_listings = json.loads(json_content)

        # RemoteOK retourne une liste de dicts, le premier élément est un metadata dict
        if isinstance(job_listings, list) and len(job_listings) > 0:
            job_listings = job_listings[1:]  # Skip metadata

        logger.info(f"📋 {len(job_listings)} offres trouvées dans l'API")

    except json.JSONDecodeError as e:
        logger.error(f"❌ Erreur de parsing JSON: {e}")
        return jobs_data

    # Extrait les données de chaque offre
    for job_element in job_listings:
        try:
            job_data = _extract_job_data(job_element, category)
            if job_data:
                jobs_data.append(job_data)
        except Exception as e:
            logger.warning(f"⚠️ Erreur lors de l'extraction d'une offre: {e}")
            continue

    logger.info(f"✅ Scraping terminé: {len(jobs_data)} offres extraites avec succès")
    return jobs_data


def _fetch_page_with_retry(url: str, max_retries: int = None) -> Optional[str]:
    """
    Effectue une requête HTTP avec retry automatique en cas d'échec.

    Args:
        url: URL à récupérer
        max_retries: Nombre maximum de tentatives (utilise settings si None)

    Returns:
        Contenu HTML de la page, ou None si échec
    """
    if max_retries is None:
        max_retries = settings.max_retries

    headers = {
        "User-Agent": settings.user_agent,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    for attempt in range(max_retries):
        try:
            logger.info(f"🌐 Requête HTTP vers {url} (tentative {attempt + 1}/{max_retries})")
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()  # Lève une exception si code != 2xx

            # Délai respectueux entre les requêtes
            if attempt < max_retries - 1:
                time.sleep(settings.scrape_delay_seconds)

            return response.text

        except requests.RequestException as e:
            logger.warning(f"⚠️ Tentative {attempt + 1} échouée: {e}")
            if attempt < max_retries - 1:
                # Attente exponentielle entre les tentatives
                wait_time = settings.scrape_delay_seconds * (2 ** attempt)
                logger.info(f"⏳ Nouvelle tentative dans {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.error(f"❌ Échec après {max_retries} tentatives")
                return None


def _extract_job_data(job_dict: dict, category: str) -> Optional[Dict[str, str]]:
    """
    Extrait les données d'une offre d'emploi depuis un dictionnaire JSON RemoteOK.

    Args:
        job_dict: Dictionnaire contenant les données de l'offre (depuis l'API JSON)
        category: Catégorie de l'offre

    Returns:
        Dictionnaire avec les données de l'offre, ou None si extraction échoue
    """
    try:
        # RemoteOK API retourne des dictionnaires avec les clés suivantes:
        # position, company, location, tags, salary, date, url, etc.

        # Extrait les données directement depuis le dict
        job_title = job_dict.get("position", "No title")
        company_name = job_dict.get("company", "Unknown Company")
        location = job_dict.get("location", "Worldwide")

        # Construit l'URL complète
        slug = job_dict.get("slug")
        job_id = job_dict.get("id")
        if slug:
            job_url = f"https://remoteok.com/remote-jobs/{slug}"
        elif job_id:
            job_url = f"https://remoteok.com/remote-jobs/{job_id}"
        else:
            job_url = job_dict.get("url", "https://remoteok.com")

        # Extrait les autres informations
        salary_min = job_dict.get("salary_min")
        salary_max = job_dict.get("salary_max")
        if salary_min and salary_max:
            salary_range = f"${salary_min:,} - ${salary_max:,}"
        elif salary_min:
            salary_range = f"${salary_min:,}+"
        else:
            salary_range = None

        # Date de publication (timestamp epoch)
        epoch = job_dict.get("epoch")
        if epoch:
            posted_date = datetime.fromtimestamp(epoch).strftime("%Y-%m-%d")
        else:
            posted_date = None

        # Tags comme description
        tags = job_dict.get("tags", [])
        description_snippet = ", ".join(tags[:5]) if tags else job_dict.get("description", "")[:200]

        # Crée le dictionnaire de données normalisé
        job_data = {
            "job_title": job_title,
            "company_name": company_name,
            "location": location,
            "job_type": "Remote",  # RemoteOK = tout est remote
            "category": category.capitalize(),
            "salary_range": salary_range,
            "posted_date": posted_date,
            "job_url": job_url,
            "description_snippet": description_snippet,
            "is_featured": job_dict.get("featured", False),
        }

        return job_data

    except Exception as e:
        logger.error(f"❌ Erreur lors de l'extraction des données: {e}")
        return None


def scrape_all_categories() -> Dict[str, List[Dict[str, str]]]:
    """
    Scrappe toutes les catégories disponibles.

    Returns:
        Dictionnaire avec la catégorie comme clé et la liste des offres comme valeur
    """
    logger.info("🚀 Début du scraping de toutes les catégories")
    all_jobs = {}

    for category in CATEGORY_URLS.keys():
        try:
            jobs = scrape_category(category)
            all_jobs[category] = jobs

            # Délai respectueux entre les catégories
            time.sleep(settings.scrape_delay_seconds)

        except Exception as e:
            logger.error(f"❌ Erreur lors du scraping de '{category}': {e}")
            all_jobs[category] = []

    total_jobs = sum(len(jobs) for jobs in all_jobs.values())
    logger.info(f"✅ Scraping complet: {total_jobs} offres au total")

    return all_jobs


def get_available_categories() -> List[str]:
    """
    Retourne la liste des catégories disponibles pour le scraping.

    Returns:
        Liste des noms de catégories
    """
    return list(CATEGORY_URLS.keys())
