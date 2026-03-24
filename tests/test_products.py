"""
Tests automatisés pour l'API de gestion de produits.

Organisation :
- TestModels         : validation des modèles Pydantic
- TestCrudUnit       : tests unitaires de la couche crud.py
- TestApiHealth      : test du endpoint de health check
- TestApiCreate      : tests de création (POST /products)
- TestApiRead        : tests de lecture (GET /products, GET /products/{id})
- TestApiUpdate      : tests de mise à jour (PUT /products/{id})
- TestApiDelete      : tests de suppression (DELETE /products/{id})
- TestApiWorkflow    : tests de scénarios complets end-to-end

Objectif : couverture de code >= 80 %
"""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

import app.crud as crud
from app.models import Product, ProductCreate, ProductUpdate
from tests.conftest import PRODUCT_PAYLOAD, PRODUCT_PAYLOAD_2, PRODUCT_PAYLOAD_3
from app.main import app

client = TestClient(app)


# =============================================================================
# TestModels — validation des schémas Pydantic
# =============================================================================

class TestModels:
    """Tests de validation des modèles Pydantic."""

    def test_product_create_valid(self) -> None:
        """Un ProductCreate valide est instancié sans erreur."""
        p = ProductCreate(**PRODUCT_PAYLOAD)
        assert p.nom == PRODUCT_PAYLOAD["nom"]
        assert p.prix == PRODUCT_PAYLOAD["prix"]
        assert p.quantite_stock == PRODUCT_PAYLOAD["quantite_stock"]

    @pytest.mark.parametrize("prix", [0, -0.01, -100])
    def test_product_create_invalid_prix(self, prix: float) -> None:
        """Un prix <= 0 leve une ValidationError."""
        with pytest.raises(ValidationError):
            ProductCreate(**{**PRODUCT_PAYLOAD, "prix": prix})

    @pytest.mark.parametrize("stock", [-1, -100])
    def test_product_create_invalid_stock(self, stock: int) -> None:
        """Un stock negatif leve une ValidationError."""
        with pytest.raises(ValidationError):
            ProductCreate(**{**PRODUCT_PAYLOAD, "quantite_stock": stock})

    def test_product_create_invalid_nom_empty(self) -> None:
        """Un nom vide leve une ValidationError."""
        with pytest.raises(ValidationError):
            ProductCreate(**{**PRODUCT_PAYLOAD, "nom": ""})

    def test_product_create_invalid_description_empty(self) -> None:
        """Une description vide leve une ValidationError."""
        with pytest.raises(ValidationError):
            ProductCreate(**{**PRODUCT_PAYLOAD, "description": ""})

    def test_product_update_all_none_is_valid(self) -> None:
        """Un ProductUpdate vide (aucun champ) est valide."""
        update = ProductUpdate()
        assert update.nom is None
        assert update.prix is None
        assert update.quantite_stock is None
        assert update.description is None

    def test_product_update_partial(self) -> None:
        """Un ProductUpdate partiel definit uniquement les champs specifies."""
        update = ProductUpdate(prix=99.99)
        assert update.prix == 99.99
        assert update.nom is None

    def test_product_model_has_id(self) -> None:
        """Un Product complet contient le champ id."""
        p = Product(id=42, **PRODUCT_PAYLOAD)
        assert p.id == 42

    def test_product_stock_zero_is_valid(self) -> None:
        """Un stock egal a 0 est accepte (produit en rupture)."""
        p = ProductCreate(**{**PRODUCT_PAYLOAD, "quantite_stock": 0})
        assert p.quantite_stock == 0


# =============================================================================
# TestCrudUnit — tests unitaires de la couche crud
# =============================================================================

class TestCrudUnit:
    """Tests unitaires directs sur les fonctions CRUD (sans HTTP)."""

    def test_create_product_returns_correct_fields(self) -> None:
        """La creation retourne un Product avec tous les champs corrects."""
        data = ProductCreate(**PRODUCT_PAYLOAD)
        product = crud.create_product(data)
        assert product.id == 1
        assert product.nom == PRODUCT_PAYLOAD["nom"]
        assert product.description == PRODUCT_PAYLOAD["description"]
        assert product.prix == PRODUCT_PAYLOAD["prix"]
        assert product.quantite_stock == PRODUCT_PAYLOAD["quantite_stock"]

    def test_create_multiple_products_increments_id(self) -> None:
        """Les IDs sont auto-incrementes de facon sequentielle."""
        p1 = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        p2 = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD_2))
        p3 = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD_3))
        assert p1.id == 1
        assert p2.id == 2
        assert p3.id == 3

    def test_get_all_products_initially_empty(self) -> None:
        """La liste est vide apres reset."""
        assert crud.get_all_products() == []

    def test_get_all_products_returns_all(self) -> None:
        """get_all_products retourne exactement le nombre de produits crees."""
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD_2))
        assert len(crud.get_all_products()) == 2

    def test_get_product_by_id_found(self) -> None:
        """get_product_by_id retourne le bon produit pour un id valide."""
        created = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        found = crud.get_product_by_id(created.id)
        assert found is not None
        assert found.id == created.id
        assert found.nom == PRODUCT_PAYLOAD["nom"]

    def test_get_product_by_id_not_found(self) -> None:
        """get_product_by_id retourne None pour un id inexistant."""
        assert crud.get_product_by_id(9999) is None

    def test_update_product_all_fields(self) -> None:
        """La mise a jour complete modifie tous les champs du produit."""
        created = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        update = ProductUpdate(
            nom="Nouveau nom",
            description="Nouvelle description",
            prix=99.0,
            quantite_stock=5,
        )
        updated = crud.update_product(created.id, update)
        assert updated is not None
        assert updated.nom == "Nouveau nom"
        assert updated.description == "Nouvelle description"
        assert updated.prix == 99.0
        assert updated.quantite_stock == 5

    def test_update_product_only_prix(self) -> None:
        """La mise a jour partielle (prix uniquement) laisse les autres champs intacts."""
        created = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        updated = crud.update_product(created.id, ProductUpdate(prix=199.99))
        assert updated is not None
        assert updated.prix == 199.99
        assert updated.nom == PRODUCT_PAYLOAD["nom"]
        assert updated.description == PRODUCT_PAYLOAD["description"]
        assert updated.quantite_stock == PRODUCT_PAYLOAD["quantite_stock"]

    def test_update_product_only_stock(self) -> None:
        """La mise a jour partielle (stock uniquement) laisse les autres champs intacts."""
        created = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        updated = crud.update_product(created.id, ProductUpdate(quantite_stock=0))
        assert updated is not None
        assert updated.quantite_stock == 0
        assert updated.prix == PRODUCT_PAYLOAD["prix"]

    def test_update_product_not_found_returns_none(self) -> None:
        """La mise a jour d'un id inexistant retourne None."""
        result = crud.update_product(9999, ProductUpdate(prix=10.0))
        assert result is None

    def test_delete_product_success(self) -> None:
        """La suppression d'un produit existant retourne True et supprime le produit."""
        created = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        assert crud.delete_product(created.id) is True
        assert crud.get_product_by_id(created.id) is None

    def test_delete_product_not_found_returns_false(self) -> None:
        """La suppression d'un id inexistant retourne False."""
        assert crud.delete_product(9999) is False

    def test_delete_reduces_list_count(self) -> None:
        """Supprimer un produit reduit la liste de 1."""
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD_2))
        crud.delete_product(1)
        assert len(crud.get_all_products()) == 1

    def test_reset_store_clears_all(self) -> None:
        """reset_store vide entierement le stockage."""
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD_2))
        crud.reset_store()
        assert crud.get_all_products() == []

    def test_reset_store_resets_id_counter(self) -> None:
        """Apres un reset, le prochain produit recoit l'id 1."""
        crud.create_product(ProductCreate(**PRODUCT_PAYLOAD))
        crud.reset_store()
        new_product = crud.create_product(ProductCreate(**PRODUCT_PAYLOAD_2))
        assert new_product.id == 1


# =============================================================================
# TestApiHealth — health check
# =============================================================================

class TestApiHealth:
    """Tests du endpoint de health check."""

    def test_root_returns_200(self) -> None:
        """GET / retourne 200."""
        assert client.get("/").status_code == 200

    def test_root_contains_message(self) -> None:
        """GET / retourne un champ 'message'."""
        assert "message" in client.get("/").json()

    def test_root_contains_version(self) -> None:
        """GET / retourne un champ 'version'."""
        assert "version" in client.get("/").json()


# =============================================================================
# TestApiCreate — POST /products
# =============================================================================

class TestApiCreate:
    """Tests de l'endpoint POST /products."""

    def test_create_returns_201(self) -> None:
        """POST /products retourne le code 201 Created."""
        assert client.post("/products", json=PRODUCT_PAYLOAD).status_code == 201

    def test_create_returns_product_with_id(self) -> None:
        """Le produit cree contient un id genere automatiquement."""
        data = client.post("/products", json=PRODUCT_PAYLOAD).json()
        assert "id" in data
        assert data["id"] == 1

    def test_create_returns_correct_fields(self) -> None:
        """Tous les champs du produit cree correspondent aux donnees envoyees."""
        data = client.post("/products", json=PRODUCT_PAYLOAD).json()
        assert data["nom"] == PRODUCT_PAYLOAD["nom"]
        assert data["description"] == PRODUCT_PAYLOAD["description"]
        assert data["prix"] == PRODUCT_PAYLOAD["prix"]
        assert data["quantite_stock"] == PRODUCT_PAYLOAD["quantite_stock"]

    @pytest.mark.parametrize("prix", [0, -1, -0.01])
    def test_create_invalid_prix_returns_422(self, prix: float) -> None:
        """POST avec un prix <= 0 retourne 422 Unprocessable Entity."""
        assert client.post("/products", json={**PRODUCT_PAYLOAD, "prix": prix}).status_code == 422

    @pytest.mark.parametrize("stock", [-1, -10])
    def test_create_invalid_stock_returns_422(self, stock: int) -> None:
        """POST avec un stock negatif retourne 422 Unprocessable Entity."""
        assert client.post("/products", json={**PRODUCT_PAYLOAD, "quantite_stock": stock}).status_code == 422

    def test_create_missing_required_field_returns_422(self) -> None:
        """POST sans le champ 'nom' retourne 422."""
        payload = {k: v for k, v in PRODUCT_PAYLOAD.items() if k != "nom"}
        assert client.post("/products", json=payload).status_code == 422

    def test_create_zero_stock_is_accepted(self) -> None:
        """POST avec un stock de 0 est accepte (rupture de stock)."""
        response = client.post("/products", json={**PRODUCT_PAYLOAD, "quantite_stock": 0})
        assert response.status_code == 201
        assert response.json()["quantite_stock"] == 0

    def test_create_multiple_products_have_sequential_ids(self) -> None:
        """Plusieurs creations successives generent des ids sequentiels."""
        ids = [
            client.post("/products", json=p).json()["id"]
            for p in [PRODUCT_PAYLOAD, PRODUCT_PAYLOAD_2, PRODUCT_PAYLOAD_3]
        ]
        assert ids == [1, 2, 3]


# =============================================================================
# TestApiRead — GET /products  &  GET /products/{id}
# =============================================================================

class TestApiRead:
    """Tests des endpoints de lecture GET."""

    def test_list_empty_returns_200_and_empty_list(self) -> None:
        """GET /products retourne 200 et une liste vide si aucun produit."""
        response = client.get("/products")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_returns_all_products(self) -> None:
        """GET /products retourne tous les produits apres creation."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        client.post("/products", json=PRODUCT_PAYLOAD_2)
        assert len(client.get("/products").json()) == 2

    def test_list_product_fields_are_complete(self) -> None:
        """Chaque produit de la liste contient tous les champs attendus."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        products = client.get("/products").json()
        required_keys = {"id", "nom", "description", "prix", "quantite_stock"}
        assert required_keys.issubset(products[0].keys())

    def test_get_by_id_returns_200(self) -> None:
        """GET /products/{id} retourne 200 pour un id existant."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.get("/products/1").status_code == 200

    def test_get_by_id_returns_correct_product(self) -> None:
        """GET /products/{id} retourne le bon produit."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        data = client.get("/products/1").json()
        assert data["nom"] == PRODUCT_PAYLOAD["nom"]
        assert data["prix"] == PRODUCT_PAYLOAD["prix"]

    def test_get_by_id_not_found_returns_404(self) -> None:
        """GET /products/{id} retourne 404 pour un id inexistant."""
        assert client.get("/products/9999").status_code == 404

    def test_get_by_id_not_found_contains_detail(self) -> None:
        """Le message d'erreur 404 contient un champ 'detail'."""
        assert "detail" in client.get("/products/9999").json()

    def test_get_correct_product_among_multiple(self) -> None:
        """GET /products/{id} retourne le bon produit parmi plusieurs."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        client.post("/products", json=PRODUCT_PAYLOAD_2)
        data = client.get("/products/2").json()
        assert data["nom"] == PRODUCT_PAYLOAD_2["nom"]


# =============================================================================
# TestApiUpdate — PUT /products/{id}
# =============================================================================

class TestApiUpdate:
    """Tests de l'endpoint PUT /products/{id}."""

    def test_update_returns_200(self) -> None:
        """PUT /products/{id} retourne 200 pour un produit existant."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.put("/products/1", json={"nom": "Nouveau nom"}).status_code == 200

    def test_update_modifies_nom(self) -> None:
        """PUT modifie correctement le champ nom."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.put("/products/1", json={"nom": "T-shirt rouge"}).json()["nom"] == "T-shirt rouge"

    def test_update_modifies_prix(self) -> None:
        """PUT modifie correctement le champ prix."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.put("/products/1", json={"prix": 29.99}).json()["prix"] == 29.99

    def test_update_modifies_stock(self) -> None:
        """PUT modifie correctement la quantite_stock."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.put("/products/1", json={"quantite_stock": 0}).json()["quantite_stock"] == 0

    def test_update_partial_preserves_other_fields(self) -> None:
        """La mise a jour partielle ne touche pas les champs non specifies."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        data = client.put("/products/1", json={"prix": 24.99}).json()
        assert data["nom"] == PRODUCT_PAYLOAD["nom"]
        assert data["description"] == PRODUCT_PAYLOAD["description"]
        assert data["quantite_stock"] == PRODUCT_PAYLOAD["quantite_stock"]

    def test_update_not_found_returns_404(self) -> None:
        """PUT /products/{id} retourne 404 pour un id inexistant."""
        assert client.put("/products/9999", json={"prix": 10.0}).status_code == 404

    def test_update_invalid_prix_returns_422(self) -> None:
        """PUT avec un prix <= 0 retourne 422."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.put("/products/1", json={"prix": -5.0}).status_code == 422

    def test_update_all_fields_at_once(self) -> None:
        """PUT met a jour tous les champs simultanement."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        update = {"nom": "Polo blanc", "description": "Polo coton blanc taille S", "prix": 34.99, "quantite_stock": 20}
        data = client.put("/products/1", json=update).json()
        assert data["nom"] == "Polo blanc"
        assert data["prix"] == 34.99
        assert data["quantite_stock"] == 20


# =============================================================================
# TestApiDelete — DELETE /products/{id}
# =============================================================================

class TestApiDelete:
    """Tests de l'endpoint DELETE /products/{id}."""

    def test_delete_returns_204(self) -> None:
        """DELETE /products/{id} retourne 204 No Content pour un produit existant."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        assert client.delete("/products/1").status_code == 204

    def test_delete_removes_product_from_list(self) -> None:
        """Apres suppression, le produit n'apparait plus dans GET /products."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        client.delete("/products/1")
        assert len(client.get("/products").json()) == 0

    def test_delete_makes_product_unreachable_by_id(self) -> None:
        """Apres suppression, GET /products/{id} retourne 404."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        client.delete("/products/1")
        assert client.get("/products/1").status_code == 404

    def test_delete_not_found_returns_404(self) -> None:
        """DELETE /products/{id} retourne 404 pour un id inexistant."""
        assert client.delete("/products/9999").status_code == 404

    def test_delete_only_removes_target_product(self) -> None:
        """Seul le produit cible est supprime, les autres restent intacts."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        client.post("/products", json=PRODUCT_PAYLOAD_2)
        client.delete("/products/1")
        products = client.get("/products").json()
        assert len(products) == 1
        assert products[0]["nom"] == PRODUCT_PAYLOAD_2["nom"]


# =============================================================================
# TestApiWorkflow — scenarios end-to-end
# =============================================================================

class TestApiWorkflow:
    """Tests de scenarios complets simulant une utilisation reelle."""

    def test_full_crud_lifecycle(self) -> None:
        """Cycle complet : creer -> lire -> modifier -> supprimer un produit."""
        create_resp = client.post("/products", json=PRODUCT_PAYLOAD)
        assert create_resp.status_code == 201
        product_id = create_resp.json()["id"]

        get_resp = client.get(f"/products/{product_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["nom"] == PRODUCT_PAYLOAD["nom"]

        update_resp = client.put(f"/products/{product_id}", json={"prix": 25.00})
        assert update_resp.status_code == 200
        assert update_resp.json()["prix"] == 25.00

        list_resp = client.get("/products")
        assert len(list_resp.json()) == 1
        assert list_resp.json()[0]["prix"] == 25.00

        assert client.delete(f"/products/{product_id}").status_code == 204
        assert client.get("/products").json() == []

    def test_manage_catalog_of_three_products(self) -> None:
        """Gestion d'un catalogue de 3 produits avec lectures ciblees."""
        ids = []
        for payload in [PRODUCT_PAYLOAD, PRODUCT_PAYLOAD_2, PRODUCT_PAYLOAD_3]:
            resp = client.post("/products", json=payload)
            assert resp.status_code == 201
            ids.append(resp.json()["id"])

        assert len(client.get("/products").json()) == 3

        client.put(f"/products/{ids[1]}", json={"quantite_stock": 0})
        assert client.get(f"/products/{ids[1]}").json()["quantite_stock"] == 0

        client.delete(f"/products/{ids[0]}")
        assert len(client.get("/products").json()) == 2
        assert client.get(f"/products/{ids[1]}").status_code == 200
        assert client.get(f"/products/{ids[2]}").status_code == 200

    def test_recreate_product_after_deletion_gets_new_id(self) -> None:
        """Apres suppression et re-creation, le produit recoit un nouvel id."""
        first_id = client.post("/products", json=PRODUCT_PAYLOAD).json()["id"]
        client.delete(f"/products/{first_id}")
        new_id = client.post("/products", json=PRODUCT_PAYLOAD).json()["id"]
        assert new_id != first_id

    def test_update_same_product_twice(self) -> None:
        """Deux mises a jour successives sur le meme produit sont cumulatives."""
        client.post("/products", json=PRODUCT_PAYLOAD)
        client.put("/products/1", json={"prix": 30.00})
        client.put("/products/1", json={"quantite_stock": 100})

        final = client.get("/products/1").json()
        assert final["prix"] == 30.00
        assert final["quantite_stock"] == 100
        assert final["nom"] == PRODUCT_PAYLOAD["nom"]
