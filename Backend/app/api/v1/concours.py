from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from core.database_async import get_db  # async version
from services import auth_service, concours_service
from schemas.concours import (
    ConcoursCreate, ConcoursResponse, ConcoursUpdate, CycleResponse,
    SessionConcoursCreate, SessionConcoursResponse, SessionConcoursUpdate
)
from models.users import User
from models.concours import Concours  # for search endpoint
from enums import TypeConcours, NiveauConcours

concours_router = APIRouter(prefix="/concours", tags=["Concours"])

# ========== ENDPOINTS PUBLICS (pas d'authentification requise) ==========
@concours_router.get("", response_model=List[ConcoursResponse])
async def get_all_concours(
    type_concours: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer tous les concours avec pagination et filtrage
    Accès: Public
    """
    concours = await concours_service.get_concours_list(
        db=db,
        type_concours=type_concours
    )
    return concours

@concours_router.get("/{concours_id}", response_model=ConcoursResponse)
async def get_concours_by_id(
    concours_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer un concours par son ID
    Accès: Public
    """
    concours = await concours_service.get_concours(db, concours_id)
    if not concours:
        raise HTTPException(status_code=404, detail="Concours non trouvé")
    return concours

@concours_router.get(
    "/{concours_id}/sessions",
    response_model=List[SessionConcoursResponse]
)
async def get_sessions_by_concours(
    concours_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
):
    concours = await concours_service.get_concours(db, concours_id)
    if not concours:
        raise HTTPException(status_code=404, detail="Concours non trouvé")

    return await concours_service.get_sessions_by_concours(
        db=db,
        concours_id=concours_id,
        skip=skip,
        limit=limit
    )

@concours_router.get("/stats/public")
async def get_public_stats(db: AsyncSession = Depends(get_db)):
    """
    Récupérer les statistiques publiques des concours
    Accès: Public
    """
    stats = await concours_service.get_concours_stats(db)  # méthode à rendre async
    
    # Filtrer pour ne montrer que les statistiques non sensibles
    return {
        "total_concours": stats.get("total_concours", 0),
        "total_sessions": stats.get("total_sessions", 0),
        "concours_par_type": stats.get("concours_par_type", {}),
        "sessions_par_annee": stats.get("sessions_par_annee", {}),
        "taux_utilisation": stats.get("taux_utilisation", 0)
    }

# ========== ENDPOINTS PROTÉGÉS (authentification requise) ==========
@concours_router.post("/", response_model=ConcoursResponse)
async def create_concours(
    concours_data: ConcoursCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Créer un nouveau concours
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    concours = await concours_service.create_concours(db, concours_data)
    return concours

@concours_router.put("/{concours_id}", response_model=ConcoursResponse)
async def update_concours(
    concours_id: int,
    concours_data: ConcoursUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mettre à jour un concours
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    concours = await concours_service.update_concours(db, concours_id, concours_data)
    if not concours:
        raise HTTPException(status_code=404, detail="Concours non trouvé")
    return concours

@concours_router.delete("/{concours_id}")
async def delete_concours(
    concours_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Supprimer un concours
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    success = await concours_service.delete_concours(db, concours_id)
    if not success:
        raise HTTPException(status_code=404, detail="Concours non trouvé")
    return {"message": "Concours supprimé avec succès"}

# ========== ENDPOINTS SESSIONS (protégés) ==========
@concours_router.post("/sessions/", response_model=SessionConcoursResponse)
async def create_session(
    session_data: SessionConcoursCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Créer une nouvelle session de concours
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    concours = await concours_service.get_concours(db, session_data.id_concours)
    if not concours:
        raise HTTPException(status_code=404, detail="Concours non trouvé")
    
    session = await concours_service.create_session(db, session_data)
    return session

@concours_router.get("/sessions/{session_id}", response_model=SessionConcoursResponse)
async def get_session_by_id(
    session_id: int,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer une session par son ID avec tous les détails
    Accès: Utilisateurs avec abonnement premium actif
    """
    session = await concours_service.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session non trouvée")
    return session

@concours_router.get("/{concours_id}/sessions/detailed")
async def get_sessions_by_concours_detailed(
    concours_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer toutes les sessions d'un concours avec détails complets
    Accès: Utilisateurs avec abonnement premium actif
    """
    concours = await concours_service.get_concours(db, concours_id)
    if not concours:
        raise HTTPException(status_code=404, detail="Concours non trouvé")
    
    sessions = await concours_service.get_sessions_by_concours(
        db=db,
        concours_id=concours_id,
        skip=skip,
        limit=limit
    )
    return sessions

@concours_router.get("/sessions/by-type-cycle/")
async def get_sessions_by_type_cycle(
    type_concours: TypeConcours,
    cycle_session: Optional[str] = None,
    annee: Optional[int] = None,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les sessions par type et cycle
    Accès: Utilisateurs avec abonnement premium actif
    """
    sessions = await concours_service.get_sessions_by_type_cycle(
        db=db,
        type_concurs=type_concours,
        cycle_session=cycle_session,
        annee=annee
    )
    return sessions

@concours_router.put("/sessions/{session_id}", response_model=SessionConcoursResponse)
async def update_session(
    session_id: int,
    session_data: SessionConcoursUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mettre à jour une session
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    session = await concours_service.update_session(db, session_id, session_data)
    if not session:
        raise HTTPException(status_code=404, detail="Session non trouvée")
    return session

@concours_router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Supprimer une session
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    success = await concours_service.delete_session(db, session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session non trouvée")
    return {"message": "Session supprimée avec succès"}

@concours_router.get("/stats/detailed")
async def get_detailed_stats(
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les statistiques détaillées des concours
    Accès: Administrateur uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé. Administrateurs uniquement")
    
    stats = await concours_service.get_concours_stats(db)
    return stats

@concours_router.get("/{concours_id}/details")
async def get_concours_details(
    concours_id: int,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer un concours avec tous ses détails
    Accès: Utilisateurs avec abonnement premium actif
    """
    details = await concours_service.get_concours_with_details(db, concours_id)
    if not details:
        raise HTTPException(status_code=404, detail="Concours non trouvé")
    return details

# ========== ENDPOINT POUR VÉRIFICATION D'ABONNEMENT ==========
@concours_router.get("/user/subscription/status")
async def check_subscription_status(
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Vérifier le statut d'abonnement de l'utilisateur
    Accès: Utilisateurs authentifiés
    """
    from services.payment_service import payment_service
    
    subscription = await payment_service.get_user_subscription(db, current_user.id)
    
    return {
        "has_active_subscription": subscription is not None,
        "subscription": subscription,
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email,
            "is_superuser": current_user.is_superuser
        }
    }

@concours_router.get("/search/")
async def search_concours(
    search_term: str = Query(..., min_length=2),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    Rechercher des concours par organisateur ou description
    Accès: Public
    """
    from sqlalchemy import select, or_
    
    query = select(Concours)
    if search_term:
        pattern = f"%{search_term}%"
        query = query.where(
            or_(
                Concours.organisateur.ilike(pattern),
                Concours.description.ilike(pattern)
            )
        )
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    results = result.scalars().all()
    
    return results