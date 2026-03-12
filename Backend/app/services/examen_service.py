# services/examen_service.py - VERSION ASYNCHRONE
from fastapi import HTTPException
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from collections import defaultdict
import random
import uuid

from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import IntegrityError

from schemas.examen import (
    ExamenRequest, SoumissionExamen, ExamenResponse, QuestionExamen,
    ReponseExamen, ResultatExamenResponse, DetailCorrection,
    ModeExamen
)
from models.concours import SessionConcours, Concours
from models.progression import ResultatExamen
from models.payment import Subscription
from models.question import Question, Reponse, SessionQuestion
from core.config import format_duree, parse_duree


class ExamenService:

    @staticmethod
    def generate_examen_id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    async def nb_examen_subscription(
        db: AsyncSession,
        subscription: Subscription
    ) -> int:
        """
        Retourne le nombre d'examens effectués
        pendant la période de l'abonnement actif.
        """

        start_date = subscription.start_date
        end_date = subscription.end_date or datetime.now(timezone.utc)

        # 2️⃣ Compter les examens dans la période
        total = await db.scalar(
            select(func.count())
            .select_from(ResultatExamen)
            .where(
                ResultatExamen.user_id == subscription.user_id,
                ResultatExamen.date_passage >= start_date,
                ResultatExamen.date_passage <= end_date
            )
        )

        return total or 0

    # ------------------------------------------------------------------
    # GÉNÉRATION D'EXAMEN
    # ------------------------------------------------------------------
    @staticmethod
    async def generate_examen(
        db: AsyncSession,
        request: ExamenRequest,
        subscription: Subscription
    ) -> ExamenResponse:        
        # ============================================================
        # 🔐 Vérification quota (sauf DEMO)
        # ============================================================

        if request.mode != ModeExamen.DEMO:
            # Vérifier limite nombre d'examens effectués
            used = await ExamenService.nb_examen_subscription(db, subscription)

            max_allowed = subscription.plan.max_concurrent_tests  # doit exister dans Plan

            if max_allowed is not None and used >= max_allowed:
                raise HTTPException(
                    status_code=403,
                    detail="Quota d'examens atteint pour votre abonnement."
                )

        from services.question_service import QuestionService  # asynchrone
        questions_examen: list[QuestionExamen] = []
        total_duree_secondes = 0
        id_session = None
        session_label = None

        # ============================================================
        # 🎯 MODE SIMULATION (session officielle)
        # ============================================================
        if request.mode == ModeExamen.SIMULATION and request.id_session:
            stmt_session = (
                select(SessionConcours)
                .where(SessionConcours.id_session == request.id_session)
            )
            result_session = await db.execute(stmt_session)
            session_concours = result_session.unique().scalar_one_or_none()

            if not session_concours:
                raise ValueError("Aucune session trouvée")

            # Vérification d'accès (méthode à adapter si elle devient async)
            if not session_concours.est_accessible(subscription.plan.name):
                raise ValueError(f"Session non accessible avec le plan {subscription.plan.name}")

            id_session = session_concours.id_session
            session_label = f"{session_concours.annee}"

            # Récupérer les questions de la session avec leurs points
            stmt_sq = (
                select(SessionQuestion)
                .where(SessionQuestion.id_session == session_concours.id_session)
                .order_by(SessionQuestion.ordre_dans_session)
            )
            result_sq = await db.execute(stmt_sq)
            session_questions = list(result_sq.scalars().all())

            accessible_questions = []
            for sq in session_questions:
                stmt_q = select(Question).where(Question.id_question == sq.id_question)
                result_q = await db.execute(stmt_q)
                question = result_q.scalar_one_or_none()

                if question and question.est_accessible(subscription.plan.name):
                    accessible_questions.append((question, sq.points_question))

            if not accessible_questions:
                raise ValueError("Aucune question accessible pour cette session")

            if request.melanger_questions:
                random.shuffle(accessible_questions)

            if request.nombre_questions:
                accessible_questions = accessible_questions[:request.nombre_questions]

            for question, points in accessible_questions:
                # Récupérer les réponses
                stmt_reponses = (
                    select(Reponse)
                    .where(Reponse.id_question == question.id_question)
                    .order_by(Reponse.ordre_affichage)
                )
                result_reponses = await db.execute(stmt_reponses)
                reponses = list(result_reponses.scalars().all())

                reponses_examen = [
                    ReponseExamen(
                        id_reponse=r.id_reponse,
                        texte_reponse=r.texte_reponse,
                        ordre_affichage=r.ordre_affichage
                    )
                    for r in reponses
                ]

                if request.melanger_reponses:
                    random.shuffle(reponses_examen)
                    for idx, r in enumerate(reponses_examen):
                        r.ordre_affichage = idx

                questions_examen.append(
                    QuestionExamen(
                        id_question=question.id_question,
                        enonce=question.enonce,
                        type_question=question.type_question.value,
                        reponses=reponses_examen,
                        points=points,
                        temps_suggere_secondes=question.temps_estime_secondes
                    )
                )

                total_duree_secondes += question.temps_estime_secondes or 60

            duree_estimee_minutes = (
                session_concours.duree_minutes
                if request.respecter_duree_officielle and session_concours.duree_minutes
                else max(1, total_duree_secondes // 60)
            )

        # ============================================================
        # 📘 MODE EXAMEN / DEMO (aléatoire)
        # ============================================================
        else:
            selected_questions = await QuestionService.generate_random_questions(
                db=db,
                id_concours=request.id_concours,
                plan_utilisateur=subscription.plan.name,
                nombre_questions=request.nombre_questions,
                difficulte=request.difficulte.value if request.difficulte else None,
                themes=request.themes
            )

            for question in selected_questions:
                reponses = await QuestionService.get_reponses_for_question(
                    db, question.id_question
                )

                shuffled_reponses = random.sample(reponses, len(reponses))
                question_reponses = [
                    ReponseExamen(
                        id_reponse=r.id_reponse,
                        texte_reponse=r.texte_reponse,
                        ordre_affichage=r.ordre_affichage
                    )
                    for r in shuffled_reponses
                ]

                questions_examen.append(
                    QuestionExamen(
                        id_question=question.id_question,
                        enonce=question.enonce,
                        type_question=question.type_question.value,
                        reponses=question_reponses,
                        points=1,
                        temps_suggere_secondes=question.temps_estime_secondes or 60
                    )
                )

                total_duree_secondes += question.temps_estime_secondes or 60

            duree_estimee_minutes = max(1, total_duree_secondes // 60)
            if request.mode == ModeExamen.EXAMEN:
                duree_estimee_minutes = max(duree_estimee_minutes, 30)

        # ============================================================
        # 🧠 INFOS CONCOURS / CYCLE
        # ============================================================
        stmt_concours = select(Concours).where(Concours.id_concours == request.id_concours)
        result_concours = await db.execute(stmt_concours)
        concours = result_concours.scalar_one_or_none()

        return ExamenResponse(
            examen_uuid=str(uuid.uuid4()),
            id_concours=request.id_concours,
            type_concours=concours.type_concours,
            id_session=id_session,
            session=session_label,
            questions=questions_examen,
            mode=request.mode,
            nombre_questions=len(questions_examen),
            duree_estimee_minutes=duree_estimee_minutes,
            timestamp_generation=datetime.now(timezone.utc),
            instructions={
                "mode": request.mode.value,
                "plan_utilise": subscription.plan.name,
                "themes": request.themes or [],
                "difficulte": request.difficulte.value if request.difficulte else "mixte",
                "session_id": id_session
            }
        )

    # ------------------------------------------------------------------
    # ÉVALUATION D'EXAMEN
    # ------------------------------------------------------------------
    @staticmethod
    async def evaluate_examen(
        db: AsyncSession,
        user_id: int,
        soumission: SoumissionExamen,
        save: bool = True
    ) -> ResultatExamenResponse:
        from services.question_service import QuestionService

        score = 0
        total_points = 0
        details_correction: List[DetailCorrection] = []

        ordre_questions = soumission.ordre_questions
        questions_ordonnee = sorted(ordre_questions.items(), key=lambda item: item[1])

        for question_id, ordre in questions_ordonnee:
            stmt_q = select(Question).where(Question.id_question == question_id)
            result_q = await db.execute(stmt_q)
            question = result_q.scalar_one_or_none()

            if not question:
                continue

            reponse_ids = soumission.reponses.get(question_id)

            evaluation = await QuestionService.evaluate_answer(
                db=db,
                question_id=question_id,
                reponse_ids=reponse_ids
            )

            points_max = 1
            points_obtenus = points_max if evaluation.get("correct") else 0

            score += points_obtenus
            total_points += points_max

            # Texte réponse utilisateur
            reponses_user = []
            if isinstance(reponse_ids, int):
                stmt_ru = select(Reponse).where(Reponse.id_reponse == reponse_ids)
                result_ru = await db.execute(stmt_ru)
                reponses_user = list(result_ru.scalars().all())
            elif isinstance(reponse_ids, list) and reponse_ids:
                stmt_ru = select(Reponse).where(Reponse.id_reponse.in_(reponse_ids))
                result_ru = await db.execute(stmt_ru)
                reponses_user = list(result_ru.scalars().all())

            texte_reponse_utilisateur = (
                ", ".join(r.texte_reponse for r in reponses_user)
                if reponses_user else None
            )

            # Bonnes réponses
            correct_reponses = evaluation.get("correct_reponses") or []
            texte_bonnes_reponses = ", ".join(r.texte_reponse for r in correct_reponses)

            detail = DetailCorrection(
                question_enonce=question.enonce or "",
                type_question=question.type_question.value,
                reponse_texte_utilisateur=(
                    texte_reponse_utilisateur if not evaluation.get("correct") else None
                ),
                reponse_texte_correcte=texte_bonnes_reponses,
                est_correcte=bool(evaluation.get("correct")),
                explication=question.explication,
                niveau_difficulte=(
                    question.niveau_difficulte.value
                    if question.niveau_difficulte else None
                ),
                tags=list(question.tags) if question.tags else None
            )
            details_correction.append(detail)

        # Calculs
        total_questions = total_points
        pourcentage = (score / total_points * 100) if total_points > 0 else 0
        note_sur_20 = (pourcentage * 20) / 100

        recommendations = ExamenService.generate_recommendations(details_correction, pourcentage)

        # Mode texte pour l'affichage
        if soumission.mode.value == "demo":
            mode = "la démonstration"
        elif soumission.mode.value == "examen":
            mode = "l'examen"
        else:
            mode = "la simulation"

        # Récupération des infos concours/cycle/session
        concours_type = None
        session_str = None

        if soumission.id_session:
            stmt_sess = (
                select(SessionConcours)
                .options(
                    joinedload(SessionConcours.concours),
                    joinedload(SessionConcours.cycle)
                )
                .where(SessionConcours.id_session == soumission.id_session)
            )
            result_sess = await db.execute(stmt_sess)
            session_obj = result_sess.unique().scalar_one_or_none()
            if session_obj:
                concours_type = session_obj.concours.type_concours if session_obj.concours else None
                session_str = str(session_obj.annee)
        else:
            if soumission.id_concours:
                stmt_c = select(Concours.type_concours).where(Concours.id_concours == soumission.id_concours)
                result_c = await db.execute(stmt_c)
                concours_type = result_c.scalar_one_or_none()

        resultat = ResultatExamenResponse(
            examen_uuid=soumission.examen_uuid,
            type_concours=concours_type or "",
            session=session_str,
            mode=mode,
            score=score,
            total_questions=total_questions,
            pourcentage=round(pourcentage, 2),
            duree=format_duree(soumission.duree_secondes),
            note_sur_20=round(note_sur_20, 2),
            details_correction=details_correction,
            statistiques={
                "temps_moyen_question": (
                    soumission.duree_secondes / total_questions
                    if total_questions > 0 else 0
                ),
                "pourcentage_reussite": round(pourcentage, 2),
                "questions_correctes": score,
                "questions_incorrectes": total_questions - score
            },
            recommendations=recommendations,
            date_soumission=datetime.now(timezone.utc)
        )

        if soumission.mode.value != 'demo' and save:
            await ExamenService.save_examen_result(
                db=db,
                user_id=user_id,
                soumission=soumission,
                resultat=resultat
            )

        return resultat

    # ------------------------------------------------------------------
    # SAUVEGARDE RÉSULTAT
    # ------------------------------------------------------------------
    @staticmethod
    async def save_examen_result(
        db: AsyncSession,
        user_id: int,
        soumission: SoumissionExamen,
        resultat: ResultatExamenResponse
    ) -> ResultatExamen:
        resultat_db = ResultatExamen(
            user_id=user_id,
            examen_uuid=resultat.examen_uuid,  # ou soumission.examen_uuid
            id_session=soumission.id_session,
            id_concours=soumission.id_concours,
            id_cycle=soumission.id_cycle,
            mode=soumission.mode.value,
            score=resultat.score,
            total_questions=resultat.total_questions,
            pourcentage=resultat.pourcentage,
            duree=resultat.duree,  # au format HH:MM:SS (conservé)
            reponses_donnees=soumission.reponses,  # correspond au mapping réponses
            ordre_questions=soumission.ordre_questions  # ajout ordre des questions
        )

        try:
            db.add(resultat_db)
            await db.commit()
            await db.refresh(resultat_db)
            return resultat_db
        except IntegrityError as e:
            await db.rollback()
            raise ValueError("Impossible de sauvegarder le résultat : violation de clé étrangère ou autre contrainte.") from e
        except Exception as e:
            await db.rollback()
            raise

    # ------------------------------------------------------------------
    # RÉCUPÉRATION D'UN RÉSULTAT
    # ------------------------------------------------------------------
    @staticmethod
    async def get_resultat(
        db: AsyncSession,
        user_id: int,
        uuid: str
    ) -> Optional[ResultatExamenResponse]:
        stmt = (
            select(ResultatExamen)
            .options(
                joinedload(ResultatExamen.concours),
                joinedload(ResultatExamen.cycle),
                joinedload(ResultatExamen.session),
            )
            .where(
                ResultatExamen.user_id == user_id,
                ResultatExamen.examen_uuid == uuid
            )
        )
        result = await db.execute(stmt)
        resultat_db = result.unique().scalar_one_or_none()

        if not resultat_db:
            return None
        
        soumission = SoumissionExamen(
            id_concours=resultat_db.id_concours,
            id_cycle=resultat_db.id_cycle,
            id_session=resultat_db.id_session,
            examen_uuid=resultat_db.examen_uuid,
            mode=ModeExamen(resultat_db.mode),
            reponses=resultat_db.reponses_donnees,
            ordre_questions=resultat_db.ordre_questions,
            duree_secondes=parse_duree(resultat_db.duree)
        )

        return await ExamenService.evaluate_examen(db, user_id, soumission, False)

    # ------------------------------------------------------------------
    # RECOMMANDATIONS
    # ------------------------------------------------------------------
    @staticmethod
    def generate_recommendations(
        details_correction: List[DetailCorrection],
        pourcentage: float
    ) -> List[str]:
        recommendations = []

        if pourcentage < 50:
            recommendations.append("Nous vous recommandons de revoir les bases avant de passer un nouvel examen.")
            recommendations.append("Pratiquez davantage avec des exercices d'entraînement.")
        elif pourcentage < 70:
            recommendations.append("Vous avez un niveau correct. Continuez à vous entraîner pour progresser.")
            recommendations.append("Concentrez-vous sur les questions que vous avez manquées.")
        elif pourcentage < 90:
            recommendations.append("Excellent travail ! Vous maîtrisez bien le sujet.")
            recommendations.append("Pour atteindre l'excellence, travaillez les détails et les cas particuliers.")
        else:
            recommendations.append("Performance exceptionnelle ! Vous êtes prêt pour le concours.")

        incorrect_count = sum(1 for d in details_correction if not d.est_correcte)
        if incorrect_count > 0:
            recommendations.append(f"Vous avez raté {incorrect_count} question(s). Revenez sur ces points précis.")

        return recommendations

    # ------------------------------------------------------------------
    # HISTORIQUE ET STATISTIQUES UTILISATEUR
    # ------------------------------------------------------------------
    @staticmethod
    async def get_user_exam_history(
        db: AsyncSession,
        subscription: Subscription,
        offset: int,
        id_concours: Optional[int] = None,
        limit: int = 10
    ) -> List[ResultatExamen]:

        start_date = subscription.start_date
        end_date = subscription.end_date or datetime.now(timezone.utc)

        stmt = (
            select(ResultatExamen)
            .options(
                joinedload(ResultatExamen.concours)
            )
            .where(
                ResultatExamen.user_id == subscription.user_id,
                ResultatExamen.date_passage >= start_date,
                ResultatExamen.date_passage <= end_date
            )
        )

        if id_concours:
            stmt = stmt.where(ResultatExamen.id_concours == id_concours)

        stmt = (
            stmt
            .order_by(desc(ResultatExamen.date_passage))
            .offset(offset)
            .limit(limit)
        )

        result = await db.execute(stmt)
        return list(result.unique().scalars().all())


    @staticmethod
    async def get_user_exam_stats(
        db: AsyncSession,
        subscription: Subscription,
        id_concours: Optional[int] = None
    ) -> Dict[str, Any]:

        start_date = subscription.start_date
        end_date = subscription.end_date or datetime.now(timezone.utc)

        stmt = (
            select(ResultatExamen)
            .where(
                ResultatExamen.user_id == subscription.user_id,
                ResultatExamen.date_passage >= start_date,
                ResultatExamen.date_passage <= end_date
            )
        )

        if id_concours:
            stmt = stmt.where(ResultatExamen.id_concours == id_concours)

        result = await db.execute(stmt)
        results = list(result.scalars().all())

        if not results:
            return {
                "total_examens_passes": 0,
                "meilleur_score": 0,
                "score_moyen": 0,
                "temps_moyen_secondes": 0,
                "themes_maitrises": [],
                "themes_a_travailler": [],
                "evolution_scores": []
            }

        total_examens = len(results)
        meilleur_score = max(r.pourcentage for r in results)
        score_moyen = sum(r.pourcentage for r in results) / total_examens
        temps_moyen = sum(parse_duree(r.duree) for r in results) / total_examens

        # =====================================================
        # 🎯 ANALYSE DES THEMES
        # =====================================================

        # Récupérer tous les ids de questions passées
        question_ids = set()

        for r in results:
            if r.ordre_questions:
                question_ids.update(
                    int(q_id) for q_id in r.ordre_questions.values()
                )

        if question_ids:
            stmt_questions = select(Question).where(
                Question.id_question.in_(question_ids)
            )
            result_q = await db.execute(stmt_questions)
            questions = result_q.scalars().all()
        else:
            questions = []

        # Grouper par matière
        stats_matiere = defaultdict(list)

        for r in results:
            if not r.ordre_questions:
                continue

            for q_id in r.ordre_questions.values():
                q = next((qq for qq in questions if qq.id_question == int(q_id)), None)
                if q:
                    stats_matiere[q.matiere.value].append(r.pourcentage)

        themes_maitrises = []
        themes_a_travailler = []

        for matiere, scores in stats_matiere.items():
            moyenne = sum(scores) / len(scores)

            if moyenne >= 60:
                themes_maitrises.append(matiere)
            else:
                themes_a_travailler.append(matiere)

        # =====================================================
        # Evolution
        # =====================================================

        evolution = [
            {
                "date": r.date_passage.isoformat(),
                "score": r.pourcentage
            }
            for r in sorted(results, key=lambda x: x.date_passage)[-10:]
        ]

        return {
            "total_examens_passes": total_examens,
            "meilleur_score": round(meilleur_score, 2),
            "score_moyen": round(score_moyen, 2),
            "temps_moyen_secondes": round(temps_moyen, 2),
            "themes_maitrises": themes_maitrises,
            "themes_a_travailler": themes_a_travailler,
            "evolution_scores": evolution
        }