"""
Point d'entrée Vercel pour l'application FastAPI.

L'app FastAPI est montée sous le préfixe /api afin que :
- les appels API passent par  /api/products, /api/docs, etc.
- la racine /  reste disponible pour le frontend statique (public/)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI                   # noqa: E402
from app.main import app as fastapi_app       # noqa: E402

# Wrapper qui monte l'app FastAPI sous /api
app = FastAPI(title="Vercel Gateway")
app.mount("/api", fastapi_app)

__all__ = ["app"]
