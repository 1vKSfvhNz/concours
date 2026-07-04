# routes/examen_public.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database_async import get_db
from services import examen_public_service
from schemas.examen import ExamenResponse, ResultatExamenResponse, CorrectionRequest
from schemas.concours import ConcoursDemoResponse
from models.question import Question
from models.concours import Concours

examen_public_router = APIRouter(prefix="/examen/demo", tags=["Examen Démo"])


@examen_public_router.get("/concours-disponibles", response_model=ConcoursDemoResponse)
async def get_available_concours_for_demo(
    db: AsyncSession = Depends(get_db)
):
    """
    Récupère la liste des concours disponibles pour les tests démo
    """
    try:
        concours = await examen_public_service.get_concours_disponibles(db)
        return {
            "total": len(concours),
            "concours": concours,
            "message": "Liste des concours disponibles pour les tests démo",
            "limitations": {
                "max_questions": 20,
                "expiration": "Les résultats ne sont pas sauvegardés",
                "access": "Public, aucune authentification requise"
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération des concours: {str(e)}"
        )

@examen_public_router.post("/generer", response_model=ExamenResponse)
async def generate_demo_exam(
    type_concours: str,
    nombre_questions: int = Query(..., ge=5, le=20),
    db: AsyncSession = Depends(get_db)
):
    """
    Génère un examen QCM démo sans authentification
    """
    try:
        # =====================================================
        # 🔎 Récupérer le concours via le modèle
        # =====================================================
        stmt = select(Concours).where(
            Concours.type_concours.ilike(type_concours.strip())
        )
        result = await db.execute(stmt)
        concours = result.scalar_one_or_none()

        if not concours:
            raise HTTPException(
                status_code=404,
                detail=f"Concours '{type_concours}' introuvable"
            )

        # =====================================================
        # 🎯 Génération examen DEMO
        # =====================================================
        examen = await examen_public_service.generer_examen_demo(
            db=db,
            id_concours=concours.id_concours,  # ✅ FIX
            nombre_questions=nombre_questions
        )

        # =====================================================
        # ✨ Message bonus
        # =====================================================
        if examen.instructions:
            examen.instructions["message"] = (
                "Cet examen est une démonstration. "
                "Pour accéder à plus de questions et sauvegarder vos résultats, "
                "créez un compte gratuit."
            )

        return examen

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération de l'examen: {str(e)}"
        )

# Dans examen_public_router.py

@examen_public_router.post("/{examen_uuid}/corriger", response_model=ResultatExamenResponse)
async def correct_demo_exam(
    examen_uuid: str,
    payload: CorrectionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Corrige un examen démo et retourne les résultats
    """
    try:
        # Vérifier que des réponses sont fournies
        if not payload.reponses:
            raise HTTPException(status_code=400, detail="Aucune réponse fournie")

        # Convertir les clés en int et les valeurs en int/list[int]
        reponses_validees = {}
        for q_id, r_value in payload.reponses.items():
            try:
                question_id = int(q_id)
                if isinstance(r_value, list):
                    reponses_validees[question_id] = [int(r) for r in r_value]
                else:
                    reponses_validees[question_id] = int(r_value)
            except (ValueError, TypeError) as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Format invalide pour la question {q_id}: {str(e)}"
                )

        # Convertir l'ordre des questions (optionnel)
        ordre_valide = {}
        if payload.ordre_questions:
            for q_id, ordre in payload.ordre_questions.items():
                try:
                    question_id = int(q_id)
                    ordre_valide[question_id] = int(ordre)
                except (ValueError, TypeError):
                    raise HTTPException(
                        status_code=400,
                        detail=f"Format invalide pour l'ordre de la question {q_id}"
                    )

        # Appeler le service
        resultat = await examen_public_service.corriger_examen_demo(
            db=db,
            examen_uuid=examen_uuid,
            type_concours=payload.type_concours,
            reponses_utilisateur=reponses_validees,
            duree_secondes=payload.duree_secondes,
            ordre_questions=ordre_valide  # Optionnel
        )

        return resultat

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la correction: {str(e)}"
        )

@examen_public_router.get("/session/{session_id}/info")
async def get_session_demo_info(
    session_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Récupère les informations d'une session pour générer une démo
    """
    try:
        info = await examen_public_service.get_session_demo_info(db, session_id)

        if not info:
            raise HTTPException(
                status_code=404,
                detail="Session non disponible pour les démos "
                       "ou aucune question publique trouvée"
            )

        return {
            **info,
            "instructions": {
                "type": "demo_session",
                "description": "Générez un examen basé sur cette session réelle",
                "limitations": "Questions limitées aux contenus publics"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération des informations: {str(e)}"
        )


@examen_public_router.get("/stats")
async def get_demo_stats(
    db: AsyncSession = Depends(get_db)
):
    """
    Récupère les statistiques des tests démo disponibles
    """
    try:
        concours = await examen_public_service.get_concours_disponibles(db)
        if not concours:
            return {
                "statistiques": {
                    "total_concours_disponibles": 0,
                    "total_questions_publiques": 0,
                    "moyenne_questions_par_concours": 0,
                },
                "limitations": {
                    "max_questions_par_examen": 20,
                    "types_questions": "QCM uniquement",
                    "niveaux": "Tous niveaux disponibles publiquement",
                    "sauvegarde": "Aucune sauvegarde des résultats"
                },
                "message": "Aucun concours avec des questions publiques disponibles."
            }
        
        stmt = select(Question).where(Question.est_gratuit == True)
        result = await db.execute(stmt)
        questions = result.scalars().all()

        total_questions = len(questions)
        total_concours = len(concours)

        return {
            "statistiques": {
                "total_concours_disponibles": total_concours,
                "total_questions_publiques": total_questions,
                "moyenne_questions_par_concours": round(
                    total_questions / max(1, total_concours), 1
                )
            },
            "limitations": {
                "max_questions_par_examen": 20,
                "types_questions": "QCM uniquement",
                "niveaux": "Tous niveaux disponibles publiquement",
                "sauvegarde": "Aucune sauvegarde des résultats"
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du calcul des statistiques: {str(e)}"
        )


@examen_public_router.post("/session/{session_id}/generer", response_model=ExamenResponse)
async def create_demo_simulation(
    session_id: int,
    nombre_questions: int = Query(10, ge=5, le=15),
    melanger_questions: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """
    Crée une simulation démo basée sur une session réelle
    """
    try:
        session_info = await examen_public_service.get_session_demo_info(db, session_id)

        if not session_info:
            raise HTTPException(
                status_code=404,
                detail="Session non disponible pour les démos"
            )

        max_questions = session_info["max_questions_demo"]
        if nombre_questions > max_questions:
            raise HTTPException(
                status_code=400,
                detail=f"Maximum {max_questions} questions disponibles "
                       f"pour cette session"
            )

        examen = await examen_public_service.generer_examen_par_session(
            db=db,
            session_id=session_id,
            nombre_questions=nombre_questions
        )

        examen.instructions.update({
            "type": "simulation_demo",
            "session_id": session_id,
            "session_nom": session_info["nom_session"],
            "annee": session_info["annee"],
            "duree_officielle": session_info.get("duree_officielle", 120),
            "melanger_questions": melanger_questions,
            "conseil": f"Essayez de compléter l'examen en moins de "
                      f"{session_info.get('duree_officielle', 120)} minutes "
                      f"pour simuler les conditions réelles."
        })

        return examen

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la création de la simulation: {str(e)}"
        )