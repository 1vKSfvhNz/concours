# app/core/lifespan.py
from contextlib import asynccontextmanager
from core.database_async import engine, Base
from core.logger import setup_logging  # si tu veux initialiser ton logger

@asynccontextmanager
async def lifespan(app):
    """
    Gestion du cycle de vie de l'application FastAPI.

    - Startup : création des tables, initialisation du logger, etc.
    - Shutdown : fermeture éventuelle des connexions.
    """
    # ----- STARTUP -----
    print("🔹 Démarrage de l'application...")
    
    # Initialiser le logger
    setup_logging()

    # Créer les tables de la base de données si elles n'existent pas
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Tables créées ou déjà existantes")

    # On yield pour permettre à FastAPI de continuer son exécution
    yield

    # ----- SHUTDOWN -----
    print("🔹 Arrêt de l'application...")
    await engine.dispose()  # Fermer proprement l'engine async
    print("✅ Connexion à la base fermée")
