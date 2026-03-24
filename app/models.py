"""
Modèles de données pour l'API de gestion de produits.
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class ProductBase(BaseModel):
    """Schéma de base pour un produit."""
    nom: str = Field(..., min_length=1, max_length=100, description="Nom du produit")
    description: str = Field(..., min_length=1, description="Description du produit")
    prix: float = Field(..., gt=0, description="Prix du produit (doit être positif)")
    quantite_stock: int = Field(..., ge=0, description="Quantité en stock (doit être >= 0)")


class ProductCreate(ProductBase):
    """Schéma pour la création d'un produit."""
    pass


class ProductUpdate(BaseModel):
    """Schéma pour la mise à jour partielle d'un produit."""
    nom: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, min_length=1)
    prix: Optional[float] = Field(None, gt=0)
    quantite_stock: Optional[int] = Field(None, ge=0)


class Product(ProductBase):
    """Schéma complet d'un produit (avec id)."""
    id: int = Field(..., description="Identifiant unique du produit")

    model_config = ConfigDict(from_attributes=True)
