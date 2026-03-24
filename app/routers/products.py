"""
Routeur FastAPI pour les endpoints de gestion des produits.
Séparé du fichier main.py pour respecter le principe de responsabilité unique.
"""

from typing import List

from fastapi import APIRouter, status

from app.models import Product, ProductCreate, ProductUpdate
from app.exceptions import raise_product_not_found
import app.crud as crud

router = APIRouter(
    prefix="/products",
    tags=["Produits"],
)


@router.post(
    "",
    response_model=Product,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un produit",
)
def create_product(product: ProductCreate) -> Product:
    """
    Crée un nouveau produit dans la boutique.

    - **nom** : nom du produit (1–100 caractères, obligatoire)
    - **description** : description détaillée (obligatoire)
    - **prix** : prix en euros (doit être > 0)
    - **quantite_stock** : quantité disponible (doit être >= 0)
    """
    return crud.create_product(product)


@router.get(
    "",
    response_model=List[Product],
    summary="Lister tous les produits",
)
def list_products() -> List[Product]:
    """Retourne la liste complète de tous les produits disponibles."""
    return crud.get_all_products()


@router.get(
    "/{product_id}",
    response_model=Product,
    summary="Obtenir un produit par ID",
)
def get_product(product_id: int) -> Product:
    """
    Retourne un produit identifié par son **id**.

    - Lève **404** si le produit n'existe pas.
    """
    product = crud.get_product_by_id(product_id)
    if product is None:
        raise_product_not_found(product_id)
    return product  # type: ignore[return-value]


@router.put(
    "/{product_id}",
    response_model=Product,
    summary="Modifier un produit",
)
def update_product(product_id: int, product_data: ProductUpdate) -> Product:
    """
    Met à jour un produit existant (**mise à jour partielle acceptée**).

    Seuls les champs fournis dans le corps de la requête seront modifiés.

    - Lève **404** si le produit n'existe pas.
    """
    updated = crud.update_product(product_id, product_data)
    if updated is None:
        raise_product_not_found(product_id)
    return updated  # type: ignore[return-value]


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un produit",
)
def delete_product(product_id: int) -> None:
    """
    Supprime définitivement un produit par son **id**.

    - Lève **404** si le produit n'existe pas.
    """
    deleted = crud.delete_product(product_id)
    if not deleted:
        raise_product_not_found(product_id)
