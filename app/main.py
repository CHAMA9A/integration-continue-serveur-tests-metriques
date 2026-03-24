"""
Point d'entrée de l'application FastAPI — Boutique en ligne.

Responsabilités :
- Instanciation de l'application FastAPI
- Enregistrement des routeurs
- Exposition du endpoint de health check
"""

from fastapi import FastAPI

from app.config import settings
from app.routers import products as products_router

app = FastAPI(
    title=settings.app_title,
    description=settings.app_description,
    version=settings.app_version,
)

# ─── Routeurs ─────────────────────────────────────────────────────────────────
app.include_router(products_router.router)


# ─── Health check ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"], summary="Health check")
def root() -> dict:
    """Vérifie que l'API est opérationnelle et retourne la version courante."""
    return {"message": "API Produits opérationnelle", "version": settings.app_version}
