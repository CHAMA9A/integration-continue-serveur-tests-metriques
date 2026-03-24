"""
Exceptions et gestionnaires d'erreurs personnalisés pour l'API.
Centralisés ici pour éviter la duplication et faciliter la maintenance.
"""

from fastapi import HTTPException, status


def raise_product_not_found(product_id: int) -> None:
    """Lève une HTTPException 404 formatée pour un produit introuvable."""
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Produit avec l'id {product_id} introuvable.",
    )
