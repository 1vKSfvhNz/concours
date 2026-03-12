from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select, func
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from math import ceil

from core.database_async import get_db
from services import auth_service, payment_service, CoursService
from schemas.cours import (
    CoursCreate, CoursResponse, CoursUpdate,
    ParcoursCreate, ParcoursResponse, ParcoursUpdate, CoursWithQuestions,
    CoursParcoursCreate, MatiereResponse, PaginatedCoursResponse
)
from schemas.question import QuestionResponse, ReponseResponse
from models.users import User
from models.question import Question, CoursQuestion
from enums import Matiere, NiveauConcours

cours_router = APIRouter(prefix="/cours", tags=["Cours"])

# ========== ENDPOINTS POUR ABONNÉS ==========
@cours_router.get("/matiere", response_model=List[MatiereResponse])
async def get_matiere(
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les matières
    Accès : utilisateurs authentifiés
    """
    return [
        {
            "value": matiere.name,
            "label": matiere.value.replace("_", " ").title()
        }
        for matiere in Matiere
    ]

@cours_router.get("", response_model=PaginatedCoursResponse)
async def get_all_courses(
    matiere: Optional[Matiere] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer tous les cours avec filtres
    Accès: Utilisateurs avec abonnement premium actif
    """
    
    cours = await CoursService.get_cours_list(
        db=db,
        skip=skip,
        limit=limit,
        matiere=matiere
    )
    
    total = len(cours)  # à remplacer par un vrai count si nécessaire
    
    page_num = (skip // limit) + 1
    total_pages = ceil(total / limit) if total > 0 else 1

    return {
        "data": cours,
        "total": total,
        "page": page_num,
        "limit": limit,
        "total_pages": total_pages
    }

@cours_router.get("/{cours_id}", response_model=CoursResponse)
async def get_cours_by_id(
    cours_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await auth_service.get_cours_by_user(db, current_user.id, cours_id)

@cours_router.get("/{cours_id}/with-questions", response_model=CoursWithQuestions)
async def get_cours_with_questions(
    cours_id: int,
    page: int = Query(0, ge=0),
    limit: int = Query(5, ge=1, le=10),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupère un cours avec ses questions associées, paginées et triées par ordre.
    Les questions sont limitées selon le plan de l'utilisateur.
    """

    # 1️⃣ Vérification d'accès
    cours = await auth_service.get_cours_by_user(db, current_user.id, cours_id)

    # 2️⃣ Récupération du plan utilisateur
    user_plan = await payment_service.get_user_plan(db, current_user.id)
    max_allowed = user_plan.max_questions

    # 3️⃣ Calcul pagination propre
    offset = page * limit

    # Si on dépasse la limite du plan → aucune donnée
    if offset >= max_allowed:
        return CoursWithQuestions(
            cours=cours,
            questions=[],
            stats={
                "nombre_questions_total": max_allowed,
                "questions_affichees": 0,
                "page": page,
                "limit": limit
            }
        )

    # Ajustement pour ne jamais dépasser la limite du plan
    remaining_allowed = max_allowed - offset
    effective_limit = min(limit, remaining_allowed)

    # 4️⃣ Requête limitée par le plan
    stmt = (
        select(CoursQuestion)
        .where(CoursQuestion.cours_id == cours.id_cours)
        .options(
            joinedload(CoursQuestion.question)
            .joinedload(Question.reponses)
        )
        .order_by(CoursQuestion.ordre.asc().nullsfirst())
        .offset(offset)
        .limit(effective_limit)
    )
    result = await db.execute(stmt)
    cours_questions = result.unique().scalars().all()

    # 5️⃣ Transformation DTO
    questions_response = [
        QuestionResponse(
            id_question=q.question.id_question,
            enonce=q.question.enonce,
            matiere=q.question.matiere,
            type_question=q.question.type_question,
            tags=q.question.tags or [],
            niveau_difficulte=q.question.niveau_difficulte,
            temps_estime_secondes=q.question.temps_estime_secondes,
            explication=q.question.explication,
            plan_minimum=q.question.plan_minimum,
            est_gratuit=q.question.est_gratuit,
            nombre_utilisations=q.question.nombre_utilisations,
            taux_reussite=q.question.taux_reussite,
            reponses=[
                ReponseResponse(
                    id_reponse=r.id_reponse,
                    id_question=r.id_question,
                    texte_reponse=r.texte_reponse,
                    est_correcte=r.est_correcte,
                    ordre_affichage=r.ordre_affichage,
                    annee=r.annee,
                    created_at=r.created_at
                )
                for r in q.question.reponses
            ],
            created_at=q.question.created_at,
            updated_at=q.question.updated_at
        )
        for q in cours_questions
    ]

    # 6️⃣ Total limité par le plan
    total_questions_db = await db.scalar(
        select(func.count())
        .select_from(CoursQuestion)
        .where(CoursQuestion.cours_id == cours.id_cours)
    ) or 0

    total_accessible = min(total_questions_db, max_allowed)

    return CoursWithQuestions(
        cours=cours,
        questions=questions_response,
        stats={
            "nombre_questions_total": total_accessible,
            "questions_affichees": len(questions_response),
            "page": page,
            "limit": limit
        }
    )

@cours_router.get("/recommandations")
async def get_recommended_courses(
    matiere: Optional[Matiere] = None,
    type_concours: Optional[str] = None,
    niveau_concours: Optional[NiveauConcours] = None,
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les cours recommandés
    Accès: Utilisateurs avec abonnement premium actif
    """
    query = {}
    if matiere:
        query['matiere'] = matiere
    
    recommandations = await CoursService.get_cours_list(
        db=db,
        skip=0,
        limit=limit,
        **query
    )
    
    return {
        "total": len(recommandations),
        "cours": recommandations
    }

# ========== ENDPOINTS PARCOURS ==========
@cours_router.get("/parcours/", response_model=List[ParcoursResponse])
async def get_all_parcours(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    type_concours: Optional[str] = None,
    niveau_concours: Optional[str] = None,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer tous les parcours
    Accès: Utilisateurs avec abonnement premium actif
    """
    parcours_list = await CoursService.get_parcours_list(
        db=db,
        skip=skip,
        limit=limit,
        type_concours=type_concours,
        niveau_concours=niveau_concours
    )
    return parcours_list

@cours_router.get("/parcours/{parcours_id}", response_model=ParcoursResponse)
async def get_parcours_by_id(
    parcours_id: int,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer un parcours par ID
    Accès: Utilisateurs avec abonnement premium actif
    """
    parcours = await CoursService.get_parcours(db, parcours_id)
    if not parcours:
        raise HTTPException(status_code=404, detail="Parcours non trouvé")
    return parcours

@cours_router.get("/parcours/{parcours_id}/with-details")
async def get_parcours_with_details(
    parcours_id: int,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer un parcours avec tous ses détails
    Accès: Utilisateurs avec abonnement premium actif
    """
    parcours_details = await CoursService.get_parcours_with_details(db, parcours_id)
    if not parcours_details:
        raise HTTPException(status_code=404, detail="Parcours non trouvé")
    return parcours_details

@cours_router.get("/parcours/{parcours_id}/cours")
async def get_courses_in_parcours(
    parcours_id: int,
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les cours d'un parcours
    Accès: Utilisateurs avec abonnement premium actif
    """
    cours_list = await CoursService.get_cours_in_parcours(db, parcours_id)
    return cours_list

# ========== ENDPOINTS POUR ADMINISTRATEURS ==========
@cours_router.post("/", response_model=CoursResponse)
async def create_course(
    cours_data: CoursCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Créer un nouveau cours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    cours = await CoursService.create_cours(db, cours_data)
    return cours

@cours_router.put("/{cours_id}", response_model=CoursResponse)
async def update_course(
    cours_id: int,
    cours_data: CoursUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mettre à jour un cours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    cours = await CoursService.update_cours(db, cours_id, cours_data)
    if not cours:
        raise HTTPException(status_code=404, detail="Cours non trouvé")
    return cours

@cours_router.delete("/{cours_id}")
async def delete_course(
    cours_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Supprimer un cours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    success = await CoursService.delete_cours(db, cours_id)
    if not success:
        raise HTTPException(status_code=404, detail="Cours non trouvé")
    return {"message": "Cours supprimé avec succès"}

@cours_router.post("/parcours/", response_model=ParcoursResponse)
async def create_parcours(
    parcours_data: ParcoursCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Créer un nouveau parcours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    parcours = await CoursService.create_parcours(db, parcours_data)
    return parcours

@cours_router.put("/parcours/{parcours_id}", response_model=ParcoursResponse)
async def update_parcours(
    parcours_id: int,
    parcours_data: ParcoursUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mettre à jour un parcours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    parcours = await CoursService.update_parcours(db, parcours_id, parcours_data)
    if not parcours:
        raise HTTPException(status_code=404, detail="Parcours non trouvé")
    return parcours

@cours_router.delete("/parcours/{parcours_id}")
async def delete_parcours(
    parcours_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Supprimer un parcours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    success = await CoursService.delete_parcours(db, parcours_id)
    if not success:
        raise HTTPException(status_code=404, detail="Parcours non trouvé")
    return {"message": "Parcours supprimé avec succès"}

@cours_router.post("/parcours/{parcours_id}/add-cours")
async def add_course_to_parcours(
    parcours_id: int,
    association_data: CoursParcoursCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Ajouter un cours à un parcours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    success = await CoursService.add_cours_to_parcours(
        db=db,
        parcours_id=parcours_id,
        cours_id=association_data.cours_id,
        ordre=association_data.ordre
    )
    if not success:
        raise HTTPException(status_code=400, detail="Impossible d'ajouter le cours au parcours")
    return {"message": "Cours ajouté au parcours"}

@cours_router.delete("/parcours/{parcours_id}/remove-cours")
async def remove_course_from_parcours(
    parcours_id: int,
    cours_id: int = Query(..., description="ID du cours à retirer"),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Retirer un cours d'un parcours
    Accès: Administrateurs uniquement
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    success = await CoursService.remove_cours_from_parcours(db, parcours_id, cours_id)
    if not success:
        raise HTTPException(status_code=400, detail="Impossible de retirer le cours du parcours")
    return {"message": "Cours retiré du parcours"}

# ========== ENDPOINTS DE RECHERCHE ==========
@cours_router.get("/search/")
async def search_courses(
    q: str = Query(..., min_length=2, description="Terme de recherche"),
    concours_id: Optional[int] = None,
    matiere: Optional[Matiere] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Rechercher des cours
    Accès: Utilisateurs avec abonnement premium actif
    """
    cours_list = await CoursService.get_cours_list(
        db=db,
        skip=skip,
        limit=limit,
        concours_id=concours_id,
        matiere=matiere,
        search=q
    )
    return {
        "query": q,
        "total": len(cours_list),
        "results": cours_list
    }

@cours_router.get(
    "/by-matiere/{matiere}",
    response_model=PaginatedCoursResponse
)
async def get_courses_by_matiere(
    matiere: Matiere,
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=100),
    current_user: User = Depends(auth_service.get_current_user),  # Requiert premium
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les cours par matière (paginé)
    Accès: Utilisateurs premium
    """
    skip = (page - 1) * limit
    
    cours = await CoursService.get_cours_list(
        db=db,
        skip=skip,
        limit=limit,
        matiere=matiere
    )
    
    total = len(cours)
    
    return {
        "data": cours,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": ceil(total / limit) if total > 0 else 1
    }