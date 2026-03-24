"""
Fixtures partagées pour tous les tests pytest.

conftest.py est automatiquement découvert par pytest et ses fixtures
sont disponibles dans tous les fichiers de tests sans import explicite.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
import app.crud as crud


# ─── Données de test partagées ────────────────────────────────────────────────

PRODUCT_PAYLOAD: dict = {
    "nom": "T-shirt bleu",
    "description": "T-shirt en coton 100%, taille M",
    "prix": 19.99,
    "quantite_stock": 50,
}

PRODUCT_PAYLOAD_2: dict = {
    "nom": "Jean slim",
    "description": "Jean slim coupe moderne",
    "prix": 49.99,
    "quantite_stock": 30,
}

PRODUCT_PAYLOAD_3: dict = {
    "nom": "Veste en cuir",
    "description": "Veste en cuir véritable, noire, taille L",
    "prix": 149.90,
    "quantite_stock": 10,
}


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def api_client() -> TestClient:
    """Client HTTP FastAPI partagé pour toute la session de tests."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_store_before_each_test() -> None:
    """
    Réinitialise le stockage en mémoire avant ET après chaque test.
    Cette fixture est appliquée automatiquement à tous les tests (autouse=True).
    """
    crud.reset_store()
    yield
    crud.reset_store()


@pytest.fixture
def created_product(api_client: TestClient) -> dict:
    """Crée un produit via l'API et retourne les données JSON du produit créé."""
    response = api_client.post("/products", json=PRODUCT_PAYLOAD)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def created_products(api_client: TestClient) -> list:
    """Crée deux produits via l'API et retourne la liste des données JSON."""
    r1 = api_client.post("/products", json=PRODUCT_PAYLOAD)
    r2 = api_client.post("/products", json=PRODUCT_PAYLOAD_2)
    assert r1.status_code == 201
    assert r2.status_code == 201
    return [r1.json(), r2.json()]
