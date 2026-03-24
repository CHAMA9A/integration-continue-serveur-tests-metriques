"""
Configuration centralisée de l'application.
Toutes les constantes et paramètres sont définis ici pour éviter les valeurs magiques.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres de l'application chargés depuis les variables d'environnement."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # ─── API ──────────────────────────────────────────────────────────────────
    app_title: str = "Boutique en ligne — API Produits"
    app_description: str = "API CRUD pour gérer les produits d'une boutique en ligne."
    app_version: str = "1.0.0"

    # ─── Serveur ──────────────────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000

    # ─── Messages d'erreur ────────────────────────────────────────────────────
    product_not_found_msg: str = "Produit avec l'id {product_id} introuvable."


def get_settings() -> Settings:
    """Retourne l'instance des paramètres (factory pour faciliter les tests)."""
    return Settings()


# Instance partagée dans toute l'application
settings = get_settings()
