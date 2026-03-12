# routes/progression.py
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy import select, func
from sqlalchemy.sql import desc
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List, Literal
from datetime import datetime, timedelta, timezone

from core.database_async import get_db
from services import auth_service, payment_service, progression_service, examen_service, cours_service
from schemas.progression import (
    ProgressionCoursResponse,
    DashboardResponse
)
from schemas.examen import (
    ExamenHistorique,
    ModeExamen
)

from enums import StatutProgression
from models.users import User
from models.progression import ProgressionCours, ResultatExamen
from models.cours import Cours
from models.question import Question, CoursQuestion
from models.concours import Concours

progression_router = APIRouter(prefix="/progression", tags=["Progression"])

# ========== ENDPOINTS DE PROGRESSION COURS ==========

@progression_router.get("", response_model=List[ProgressionCoursResponse])
async def get_user_progressions(
    cours_id: Optional[int] = Query(None, description="Filtrer par cours"),
    statut: Optional[str] = Query(None, description="Filtrer par statut (termine, en_cours, non_commence)"),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupère toutes les progressions de l'utilisateur connecté.
    - `cours_id` : filtre optionnel sur un cours spécifique
    - `statut`   : filtre optionnel sur le statut de la progression
    """
    # 1. Récupération des progressions depuis la base
    progressions = await progression_service.get_user_progression(
        db=db,
        user_id=current_user.id,
        cours_id=cours_id
    )

    # 2. Appliquer le filtre par statut (côté Python)
    if statut:
        if statut == "termine":
            progressions = [p for p in progressions if p is not None and p.is_termine]
        elif statut == "en_cours":
            progressions = [p for p in progressions if p is not None and not p.is_termine and p.pourcentage_completion > 0]
        elif statut == "non_commence":
            progressions = [p for p in progressions if p is not None and p.pourcentage_completion == 0]
        # si valeur inconnue → ignore le filtre

    # 3. Récupérer le nombre total de questions pour chaque cours concerné
    cours_ids = {p.cours_id for p in progressions if p is not None}
    total_questions_map = {}
    if cours_ids:
        stmt = (
            select(CoursQuestion.cours_id, func.count(CoursQuestion.question_id))
            .where(CoursQuestion.cours_id.in_(cours_ids))
            .group_by(CoursQuestion.cours_id)
        )
        result = await db.execute(stmt)
        total_questions_map = dict(result.all())

    # 4. Construction robuste de la réponse via dictionnaire + model_validate
    response_data = []
    for prog in progressions:
        if prog is None:
            continue

        total = total_questions_map.get(prog.cours_id, 0)

        # Préparer un dictionnaire propre pour la validation Pydantic
        prog_dict = {
            "id": prog.id,
            "user_id": prog.user_id,
            "cours_id": prog.cours_id,
            "pourcentage_completion": round(prog.pourcentage_completion, 2),
            "date_debut": prog.date_debut if prog.date_debut is not None else datetime.now(timezone.utc),
            "date_fin": prog.date_fin,
            "nb_questions_repondues": prog.nb_questions_repondues,
            "questions_repondues_ids": prog.questions_repondues_ids or [],
            "total_questions": total,
            "is_termine": prog.is_termine
            # statut sera calculé automatiquement par le @model_validator
        }

        try:
            response_item = ProgressionCoursResponse.model_validate(prog_dict)
            response_data.append(response_item)
        except Exception as e:
            # Loguer l'erreur mais ne pas interrompre la requête
            print(f"Erreur lors de la validation de la progression {prog.id} : {e}")
            continue

    return response_data

@progression_router.put("/avancement/{cours_id}")
async def update_course_progress(
    cours_id: int,
    question_ids: Optional[List[int]] = Body(..., embed=True),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Met à jour la progression d'un cours.
    Envoyez la liste des `id_question` auxquelles l'utilisateur a répondu.
    Le pourcentage et l'état 'terminé' sont calculés automatiquement.
    """

    cours = await auth_service.get_cours_by_user(db, current_user.id, cours_id)

    # 1. S'assurer que la progression existe (ou la créer)
    progression = await progression_service.create_progression(
        db=db,
        user_id=current_user.id,
        cours_id=cours_id
    )

    # 2. Récupérer le total de questions
    total_questions = await progression_service.get_total_questions_for_cours(db, cours_id)

    def safe_percentage(value: float) -> float:
        """S'assure que le pourcentage est entre 0 et 100"""
        return min(max(value, 0.0), 100.0)

    # 3. Si aucune question n'est fournie
    if not question_ids:
        pourcentage = safe_percentage(progression.pourcentage_completion)

        prog_data = {
            "id": progression.id,
            "user_id": progression.user_id,
            "cours_id": progression.cours_id,
            "pourcentage_completion": pourcentage,
            "date_debut": progression.date_debut,
            "date_fin": progression.date_fin,
            "nb_questions_repondues": progression.nb_questions_repondues,
            "questions_repondues_ids": progression.questions_repondues_ids or [],
            "total_questions": total_questions,
            "is_termine": pourcentage >= 100,
            "statut": (
                StatutProgression.TERMINE if pourcentage >= 100
                else StatutProgression.EN_COURS if pourcentage > 0
                else StatutProgression.NON_COMMENCE
            )
        }

        progression_response = ProgressionCoursResponse.model_validate(prog_data)
        return {
            "message": "Aucune nouvelle question à enregistrer",
            "progression": progression_response
        }

    # 4. Mise à jour avec les nouveaux IDs
    updated = await progression_service.update_progression(
        db=db,
        user_id=current_user.id,
        cours_id=cours_id,
        question_ids=question_ids
    )

    if not updated:
        raise HTTPException(status_code=400, detail="Erreur lors de la mise à jour")

    # 5. Pourcentage sûr
    pourcentage = safe_percentage(updated.pourcentage_completion)

    # 6. Préparer la réponse progression
    prog_data = {
        "id": updated.id,
        "user_id": updated.user_id,
        "cours_id": updated.cours_id,
        "pourcentage_completion": pourcentage,
        "date_debut": updated.date_debut,
        "date_fin": updated.date_fin,
        "nb_questions_repondues": updated.nb_questions_repondues,
        "questions_repondues_ids": updated.questions_repondues_ids or [],
        "total_questions": total_questions,
        "is_termine": pourcentage >= 100,
        "statut": (
            StatutProgression.TERMINE if pourcentage >= 100
            else StatutProgression.EN_COURS if pourcentage > 0
            else StatutProgression.NON_COMMENCE
        )
    }

    progression_response = ProgressionCoursResponse.model_validate(prog_data)

    return {
        "message": "Progression mise à jour",
        "progression": progression_response
    }

@progression_router.get("/cours")
async def get_courses_with_progress(
    cours_id: Optional[int] = None,
    statut: Optional[str] = None,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer tous les cours avec la progression de l'utilisateur
    """
    progressions = await progression_service.get_user_progression(db, current_user.id)
    progression_dict = {p.cours_id: p for p in progressions}

    if cours_id:
        stmt = select(Cours).where(Cours.id_cours == cours_id)
    else:
        stmt = select(Cours)
    result = await db.execute(stmt)
    cours_list = result.scalars().all()

    result_data = []
    for cours in cours_list:
        progression = progression_dict.get(cours.id_cours)

        cours_data = {
            "cours_id": cours.id_cours,
            "titre": cours.titre,
            "description": cours.description,
            "progression": progression,
            "plan_minimum": cours.plan_minimum,
            "prochaine_etape": None,
            "estimation_fin": None
        }

        if progression and not progression.is_termine:
            if progression.pourcentage_completion > 0:
                temps_restant = (cours.duree_estimee_minutes * (100 - progression.pourcentage_completion)) / 100
                cours_data["estimation_fin"] = datetime.now(timezone.utc) + timedelta(minutes=temps_restant)

        result_data.append(cours_data)

    if statut:
        if statut == "termine":
            result_data = [c for c in result_data if c["progression"] and c["progression"].is_termine]
        elif statut == "en_cours":
            result_data = [c for c in result_data if c["progression"] and not c["progression"].is_termine and c["progression"].pourcentage_completion > 0]
        elif statut == "non_commence":
            result_data = [c for c in result_data if not c["progression"] or c["progression"].pourcentage_completion == 0]

    return result_data


# ========== ENDPOINTS D'EXAMENS ==========

@progression_router.get("/examens/historique", response_model=List[ExamenHistorique])
async def get_historique_examen(
    id_concours: Optional[int] = None,
    date_passage: Optional[datetime] = None,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Récupère l'historique des examens d'un utilisateur"""
    subscription = await payment_service.get_user_subscription(db, current_user.id)
    historique = await examen_service.get_user_exam_history(
        db=db,
        subscription=subscription,
        offset=offset,
        id_concours=id_concours,
        limit=limit
    )

    if date_passage:
        historique = [h for h in historique if h.date_passage.date() == date_passage.date()]

    historique = historique[offset:offset + limit]

    result = []
    for r in historique:
        # Cycle non chargé – à adapter selon le modèle
        result.append(ExamenHistorique(
            examen_uuid=r.examen_uuid,
            type_concours=r.concours.type_concours if r.concours else None,
            mode=ModeExamen.SIMULATION.value if r.id_session else ModeExamen.EXAMEN.value,
            score=r.score,
            total_questions=r.total_questions,
            pourcentage=r.pourcentage,
            duree=r.duree,
            date_passage=r.date_passage
        ))
    return result


@progression_router.get("/examens/statistiques")
async def get_exam_statistics(
    id_concours: Optional[int] = None,
    id_cycle: Optional[int] = None,
    period: str = Query("all", regex="^(all|week|month|year)$"),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les statistiques des examens
    """
    subscription = await payment_service.get_user_subscription(db, current_user.id)
    stats = await examen_service.get_user_exam_stats(
        db=db,
        subscription=subscription,
        id_concours=id_concours
    )

    if period != "all":
        historique = await examen_service.get_user_exam_history(
            db=db,
            subscription=subscription,
            id_concours=id_concours,
            id_cycle=id_cycle,
            limit=1000
        )

        now = datetime.now(timezone.utc)
        cutoff = {
            "week": now - timedelta(days=7),
            "month": now - timedelta(days=30),
            "year": now - timedelta(days=365)
        }[period]

        filtered = [h for h in historique if h.date_passage >= cutoff]

        if filtered:
            stats["total_examens_passes"] = len(filtered)
            stats["meilleur_score"] = max(h.pourcentage for h in filtered)
            stats["score_moyen"] = sum(h.pourcentage for h in filtered) / len(filtered)
            stats["temps_moyen_secondes"] = sum(h.duree_secondes for h in filtered) / len(filtered)
            stats["evolution_scores"] = [
                {"date": h.date_passage.isoformat(), "score": h.pourcentage}
                for h in filtered[-10:]
            ]

    return stats


# ========== ENDPOINTS DE STATISTIQUES GLOBALES ==========
@progression_router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    period: Literal["day", "week", "month"] = Query("week"),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les données du tableau de bord
    """

    now = datetime.now(timezone.utc)

    if period == "day":
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "week":
        start_date = now - timedelta(days=7)
    else:
        start_date = now - timedelta(days=30)

    # ==========================
    # PROGRESSIONS
    # ==========================
    stmt_prog = (
        select(ProgressionCours)
        .options(joinedload(ProgressionCours.cours))
        .where(
            ProgressionCours.user_id == current_user.id,
            ProgressionCours.date_debut >= start_date
        )
        .order_by(desc(ProgressionCours.date_debut))
    )

    result_prog = await db.execute(stmt_prog)
    progressions = result_prog.scalars().all()

    # ==========================
    # EXAMENS
    # ==========================
    stmt_exam = (
        select(ResultatExamen)
        .options(joinedload(ResultatExamen.concours))
        .where(
            ResultatExamen.user_id == current_user.id,
            ResultatExamen.date_passage >= start_date
        )
        .order_by(desc(ResultatExamen.date_passage))
    )

    result_exam = await db.execute(stmt_exam)
    examens = result_exam.scalars().all()

    # ==========================
    # CALCULS PÉRIODE
    # ==========================
    cours_completes = sum(1 for p in progressions if p.is_termine)
    examens_passes = len(examens)

    temps_etude = sum(
        (p.pourcentage_completion or 0) * 60 for p in progressions
    ) / 100

    # ==========================
    # STATISTIQUES GLOBALES
    # ==========================

    # Total cours commencés
    total_cours_commences = await db.scalar(
        select(func.count()).select_from(ProgressionCours).where(
            ProgressionCours.user_id == current_user.id
        )
    )

    # Total cours terminés
    total_cours_termines = await db.scalar(
        select(func.count()).select_from(ProgressionCours).where(
            ProgressionCours.user_id == current_user.id,
            ProgressionCours.is_termine == True
        )
    )

    # Total examens
    total_examens_passes = await db.scalar(
        select(func.count()).select_from(ResultatExamen).where(
            ResultatExamen.user_id == current_user.id
        )
    )

    # Scores
    score_stats = await db.execute(
        select(
            func.max(ResultatExamen.pourcentage),
            func.avg(ResultatExamen.pourcentage)
        ).where(ResultatExamen.user_id == current_user.id)
    )

    meilleur_score, score_moyen = score_stats.one()

    meilleur_score = meilleur_score or 0
    score_moyen = float(score_moyen or 0)

    pourcentage_reussite_global = score_moyen

    # ==========================
    # ACTIVITÉ RÉCENTE
    # ==========================
    activite_cours = [
        {
            "id": p.id,
            "cours_id": p.cours_id,
            "cours_titre": p.cours.titre if p.cours else "Cours inconnu",
            "pourcentage": round(p.pourcentage_completion, 2),
            "date": p.date_debut.isoformat()
        }
        for p in progressions[:5]
    ]

    activite_examens = [
        {
            "uuid": e.examen_uuid,
            "type_concours": e.concours.type_concours if e.concours else "Inconnu",
            "score": e.score,
            "total_questions": e.total_questions,
            "date": e.date_passage.isoformat()
        }
        for e in examens[:5]
    ]

    recommandations = await progression_service.get_recommandations_cours(
        db, current_user.id
    )

    return {
        "period": period,
        "cours_completes": cours_completes,
        "examens_passes": examens_passes,
        "temps_etude_minutes": round(temps_etude, 1),

        "activite_recente": {
            "cours": activite_cours,
            "examens": activite_examens
        },

        "recommandations": recommandations[:3],

        # ===== STATS GLOBALES =====
        "total_cours_commences": total_cours_commences or 0,
        "total_cours_termines": total_cours_termines or 0,
        "total_examens_passes": total_examens_passes or 0,
        "meilleur_score": round(meilleur_score, 2),
        "score_moyen": round(score_moyen, 2),
        "pourcentage_reussite_global": round(pourcentage_reussite_global, 2),
        "jours_streak": 0,  # à implémenter si besoin
        "badges_obtenus": [],
        "niveau_global": "Débutant",
        "points_experience": int(score_moyen * 10)
    }
