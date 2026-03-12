from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from core.database_async import get_db
from services import payment_service, examen_service, auth_service
from schemas.examen import (
    ExamenRequest,
    ExamenResponse,
    SoumissionExamen,
    ResultatExamenResponse,
    RequeteHistorique,
    ExamenHistorique,
    StatistiquesExamen,
    ModeExamen
)
from models.users import User
from enums import NiveauDifficulte

examen_router = APIRouter(prefix="/examen", tags=["examens"])

@examen_router.post("/generer", response_model=ExamenResponse)
async def generer_examen(
    request: ExamenRequest,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Génère un examen aléatoire selon le plan de l'utilisateur"""

    try:
        # 1️⃣ Récupérer la subscription active (avec plan)
        subscription = await payment_service.get_user_subscription(db, current_user.id)

        # 2️⃣ Générer l'examen en fonction du plan
        examen = await examen_service.generate_examen(
            db=db,
            request=request,
            subscription=subscription
        )

        return examen

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Erreur interne lors de la génération de l'examen."
        )

@examen_router.post("/soumettre", response_model=ResultatExamenResponse)
async def soumettre_examen(
    soumission: SoumissionExamen,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Soumet un examen et calcule le score"""
    try:
        resultat = await examen_service.evaluate_examen(
            db=db,
            user_id=current_user.id,
            soumission=soumission
        )
        return resultat
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'évaluation de l'examen: {str(e)}"
        )

@examen_router.get("/resultat/{uuid}", response_model=ResultatExamenResponse)
async def resultat_examen(
    uuid: str,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    resultat = await examen_service.get_resultat(db, current_user.id, uuid)

    if resultat is None:
        raise HTTPException(
            status_code=404,
            detail="Résultat introuvable"
        )

    return resultat

@examen_router.get("/statistiques", response_model=StatistiquesExamen)
async def get_statistiques_examen(
    type_concours: Optional[str] = None,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Récupère les statistiques d'examen d'un utilisateur"""
    try:
        subscription = await payment_service.get_user_subscription(db, current_user.id)
        stats_data = await examen_service.get_user_exam_stats(
            db=db,
            subscription=subscription,
            type_concours=type_concours
        )
        
        statistiques = StatistiquesExamen(
            total_examens_passes=stats_data["total_examens_passes"],
            meilleur_score=stats_data["meilleur_score"],
            score_moyen=stats_data["score_moyen"],
            temps_moyen_secondes=stats_data["temps_moyen_secondes"],
            themes_maitrises=stats_data.get("themes_maitrises", []),
            themes_a_travailler=stats_data.get("themes_a_travailler", []),
            evolution_scores=stats_data.get("evolution_scores", []),
            dernier_examen=stats_data.get("dernier_examen")
        )
        return statistiques
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération des statistiques: {str(e)}"
        )

@examen_router.get("/modes")
async def get_modes_examen():
    """Récupère la liste des modes d'examen disponibles avec clé et valeur"""
    modes = []
    for mode in ModeExamen:
        if mode.name != 'SIMULATION':
            modes.append({"name": mode.value, "value": mode.name})
        
    return {"modes": modes}

@examen_router.get("/difficultes")
async def get_difficultes_examen():
    """Récupère la liste des difficultés disponibles"""
    difficultes = [{"name": difficulte.value, "value": difficulte.name} for difficulte in NiveauDifficulte]
    return {"difficultes": difficultes}

@examen_router.post("/historique/filtre", response_model=List[ExamenHistorique])
async def filtrer_historique_examen(
    filtre: RequeteHistorique,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Filtre l'historique des examens avec plus d'options"""
    try:
        subscription = await payment_service.get_user_subscription(db, current_user.id)
        historique = await examen_service.get_user_exam_history(
            db=db,
            subscription=subscription,
            type_concours=filtre.type_concours,
            cycle_session=filtre.cycle_session,
            limit=filtre.limit + filtre.offset
        )
        
        if filtre.date_debut:
            historique = [h for h in historique if h.date_fin >= filtre.date_debut]
        if filtre.date_fin:
            historique = [h for h in historique if h.date_fin <= filtre.date_fin]
        
        historique = historique[filtre.offset:filtre.offset + filtre.limit]
        
        result = []
        for r in historique:
            result.append(ExamenHistorique(
                id_resultat=r.id,
                type_concours=r.type_concours,
                cycle_session=r.cycle_session,
                mode=ModeExamen.EXAMEN,
                score=r.score,
                total_questions=r.total_questions,
                pourcentage=r.pourcentage,
                duree_secondes=r.duree_secondes,
                date_passage=r.date_fin
            ))
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du filtrage de l'historique: {str(e)}"
        )