# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from core.config import settings
from core.database_async import engine, Base
from core.logger import setup_logging
from core.lifespan import lifespan

# Importer toutes les routes depuis __init__.py
from api.v1 import all_routers

# Configuration des logs
setup_logging()

# Création de l'application FastAPI
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure toutes les routes depuis le __init__.py
for router in all_routers:
    app.include_router(router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    """Endpoint racine avec informations sur l'API"""
    return {
        "message": f"Bienvenue sur {settings.PROJECT_NAME}",
        "version": settings.VERSION,
        "endpoints": [
            f"{settings.API_V1_STR}/auth",
            f"{settings.API_V1_STR}/concours", 
            f"{settings.API_V1_STR}/cours",
            f"{settings.API_V1_STR}/examen",
            f"{settings.API_V1_STR}/payment",
            f"{settings.API_V1_STR}/progression",
            f"{settings.API_V1_STR}/questions",
            f"{settings.API_V1_STR}/users"
        ],
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
def health_check():
    """Endpoint de vérification de santé de l'API"""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/status")
def status_check():
    """Endpoint détaillé du statut de l'API"""
    from sqlalchemy import text
    
    try:
        # Test de connexion à la base de données
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "service": settings.PROJECT_NAME,
        "status": "operational",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "database": db_status,
        "timestamp": datetime.now().isoformat(),
        "routes_registered": len(all_routers)
    }