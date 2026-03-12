# routes/examen_public.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from core.database_async import get_db
from services import examen_public_service
from schemas.examen import ExamenResponse, ResultatExamenResponse, CorrectionRequest
from schemas.concours import ConcoursDemoResponse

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
    cycle_session: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Génère un examen QCM démo sans authentification
    """
    try:
        concours_disponibles = await examen_public_service.get_concours_disponibles(db)
        types_disponibles = [c["type_concours"] for c in concours_disponibles]

        if not types_disponibles:
            raise HTTPException(
                status_code=404,
                detail="Aucun concours disponible pour les démos. Veuillez contacter l'administrateur."
            )

        type_concours_normalized = type_concours.lower().strip()
        types_disponibles_normalized = [t.lower() for t in types_disponibles]

        if type_concours_normalized not in types_disponibles_normalized:
            matching_types = [t for t in types_disponibles if type_concours_normalized in t.lower()]
            if matching_types:
                raise HTTPException(
                    status_code=400,
                    detail=f"Type de concours non disponible pour les démos. "
                           f"Suggestions: {', '.join(matching_types[:3])}"
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Type de concours non disponible. "
                           f"Types disponibles: {', '.join(types_disponibles[:10])}"
                )

        examen = await examen_public_service.generer_examen_demo(
            db=db,
            type_concours=type_concours,
            nombre_questions=nombre_questions,
            cycle_session=cycle_session
        )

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


@examen_public_router.post("/{examen_id}/corriger", response_model=ResultatExamenResponse)
async def correct_demo_exam(
    examen_id: str,
    payload: CorrectionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Corrige un examen démo et retourne les résultats
    """
    reponses = payload.reponses
    ordre_reponses = payload.ordre_reponses
    duree_secondes = payload.duree_secondes

    try:
        if not reponses:
            raise HTTPException(
                status_code=400,
                detail="Aucune réponse fournie"
            )

        reponses_validees = {}
        for q_id, r_value in reponses.items():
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

        ordre_valide = {}
        if ordre_reponses:
            for q_id, ordre in ordre_reponses.items():
                try:
                    question_id = int(q_id)
                    ordre_valide[question_id] = int(ordre)
                except (ValueError, TypeError):
                    raise HTTPException(
                        status_code=400,
                        detail=f"Format invalide pour l'ordre de la question {q_id}"
                    )

        reponses_ordonnees = {}
        if ordre_valide:
            questions_triees = sorted(
                reponses_validees.items(),
                key=lambda x: ordre_valide.get(x[0], float('inf'))
            )
            for question_id, reponse in questions_triees:
                reponses_ordonnees[question_id] = reponse
        else:
            reponses_ordonnees = reponses_validees

        resultat = await examen_public_service.corriger_examen_demo(
            db=db,
            examen_id=examen_id,
            reponses_utilisateur=reponses_ordonnees,
            duree_secondes=duree_secondes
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
                    "questions_par_type": {}
                },
                "top_concours": [],
                "limitations": {
                    "max_questions_par_examen": 20,
                    "types_questions": "QCM uniquement",
                    "niveaux": "Tous niveaux disponibles publiquement",
                    "sauvegarde": "Aucune sauvegarde des résultats"
                },
                "message": "Aucun concours avec des questions publiques disponibles."
            }

        total_questions = sum(c["questions_gratuites"] for c in concours)
        total_concours = len(concours)

        questions_par_type = {}
        for c in concours:
            questions_par_type[c["type_concours"]] = questions_par_type.get(c["type_concours"], 0) + c["questions_gratuites"]

        top_concours = sorted(
            concours,
            key=lambda x: x["questions_gratuites"],
            reverse=True
        )[:5]

        return {
            "statistiques": {
                "total_concours_disponibles": total_concours,
                "total_questions_publiques": total_questions,
                "moyenne_questions_par_concours": round(
                    total_questions / max(1, total_concours), 1
                ),
                "questions_par_type": questions_par_type
            },
            "top_concours": [
                {
                    "type": c["type_concours"],
                    "questions": c["questions_gratuites"]
                }
                for c in top_concours
            ],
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