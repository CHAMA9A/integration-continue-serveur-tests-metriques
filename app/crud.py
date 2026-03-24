"""
Opérations CRUD pour la gestion des produits en mémoire.
"""

from typing import Dict, List, Optional
from app.models import Product, ProductCreate, ProductUpdate


# Stockage en mémoire : dictionnaire {id: Product}
_products: Dict[int, Product] = {}
_next_id: int = 1


def get_all_products() -> List[Product]:
    """Retourne la liste de tous les produits."""
    return list(_products.values())


def get_product_by_id(product_id: int) -> Optional[Product]:
    """Retourne un produit par son identifiant, ou None s'il n'existe pas."""
    return _products.get(product_id)


def create_product(product_data: ProductCreate) -> Product:
    """Crée un nouveau produit et le stocke en mémoire."""
    global _next_id
    new_product = Product(id=_next_id, **product_data.model_dump())
    _products[_next_id] = new_product
    _next_id += 1
    return new_product


def update_product(product_id: int, product_data: ProductUpdate) -> Optional[Product]:
    """
    Met à jour un produit existant.
    Seuls les champs fournis (non None) sont mis à jour.
    Retourne le produit mis à jour, ou None s'il n'existe pas.
    """
    existing = _products.get(product_id)
    if existing is None:
        return None

    update_fields = product_data.model_dump(exclude_none=True)
    updated_product = existing.model_copy(update=update_fields)
    _products[product_id] = updated_product
    return updated_product


def delete_product(product_id: int) -> bool:
    """
    Supprime un produit par son identifiant.
    Retourne True si supprimé, False si inexistant.
    """
    if product_id in _products:
        del _products[product_id]
        return True
    return False


def reset_store() -> None:
    """Réinitialise le stockage (utile pour les tests)."""
    global _next_id
    _products.clear()
    _next_id = 1
