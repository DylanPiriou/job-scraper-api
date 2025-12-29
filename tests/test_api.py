"""
Tests unitaires pour l'API Job Scraper.

Ces tests vérifient que les endpoints de l'API fonctionnent correctement.
"""

from fastapi.testclient import TestClient
from app.main import app

# Crée un client de test pour FastAPI
client = TestClient(app)


def test_read_root():
    """
    Test de l'endpoint racine (/).

    Vérifie que l'API répond correctement avec un message de bienvenue.
    """
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["status"] == "running"


def test_health_check():
    """
    Test de l'endpoint de santé (/health).

    Vérifie que l'API est opérationnelle.
    """
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_list_jobs_empty():
    """
    Test de la liste des offres quand la BDD est vide.

    Vérifie que l'endpoint retourne une structure correcte même sans données.
    """
    response = client.get("/api/v1/jobs/")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "jobs" in data
    assert isinstance(data["jobs"], list)


def test_list_jobs_pagination():
    """
    Test de la pagination sur la liste des offres.

    Vérifie que les paramètres skip et limit sont correctement pris en compte.
    """
    response = client.get("/api/v1/jobs/?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert data["skip"] == 0
    assert data["limit"] == 10


def test_search_jobs_without_query():
    """
    Test de la recherche sans paramètre de requête.

    Doit retourner une erreur 422 (validation error).
    """
    response = client.get("/api/v1/jobs/search")
    assert response.status_code == 422  # Validation error


def test_search_jobs_with_query():
    """
    Test de la recherche avec un mot-clé.

    Vérifie que l'endpoint retourne une structure correcte.
    """
    response = client.get("/api/v1/jobs/search?q=python")
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert data["query"] == "python"
    assert "total" in data
    assert "jobs" in data
    assert isinstance(data["jobs"], list)


def test_get_job_not_found():
    """
    Test de récupération d'une offre inexistante.

    Doit retourner une erreur 404.
    """
    response = client.get("/api/v1/jobs/99999")
    assert response.status_code == 404


def test_get_categories():
    """
    Test de récupération des catégories.

    Vérifie que l'endpoint retourne une liste de catégories.
    """
    response = client.get("/api/v1/categories")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "categories" in data
    assert isinstance(data["categories"], list)


def test_get_available_categories():
    """
    Test de récupération des catégories disponibles pour le scraping.

    Vérifie que l'endpoint retourne les catégories configurées.
    """
    response = client.get("/api/v1/categories/available")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "categories" in data
    assert len(data["categories"]) > 0
    # Vérifie que "programming" est dans les catégories disponibles
    assert "programming" in data["categories"]


def test_scrape_invalid_category():
    """
    Test du scraping avec une catégorie invalide.

    Doit retourner une erreur 400.
    """
    response = client.post("/api/v1/scrape?category=invalid_category")
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data


# Note: Le test ci-dessous est commenté car il fait un vrai scraping
# Décommentez-le uniquement si vous voulez tester le scraping réel

# def test_scrape_programming():
#     """
#     Test du scraping de la catégorie programming.
#
#     ATTENTION: Ce test fait un vrai scraping et peut prendre du temps.
#     """
#     response = client.post("/api/v1/scrape?category=programming")
#     assert response.status_code == 200
#     data = response.json()
#     assert data["status"] == "success"
#     assert data["category"] == "programming"
#     assert "jobs_scraped" in data
#     assert "jobs_new" in data
#     assert "jobs_duplicate" in data
