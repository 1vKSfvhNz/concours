# services/examen_public_service.py - VERSION ASYNCHRONE
import random
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Optional, Union, Any

from sqlalchemy import select, func, distinct
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import format_duree
from models.concours import Concours, SessionConcours
from models.question import Question, Reponse, SessionQuestion
from schemas.examen import (
    ExamenResponse,
    QuestionExamen,
    ReponseExamen,
    ResultatExamenResponse,
    DetailCorrection,
    ModeExamen
)


class ExamenPublicService:
    """Service pour gérer les examens QCM sans authentification – version asynchrone"""

    TEMPS_PAR_NIVEAU = {
        "DEBUTANT": 45,
        "MOYEN": 60,
        "AVANCE": 90,
        "EXPERT": 120
    }

    @staticmethod
    def _get_temps_suggere(question: Question) -> int:
        if question.temps_estime_secondes and question.temps_estime_secondes > 0:
            return question.temps_estime_secondes
        if question.niveau_difficulte:
            niveau_str = (
                question.niveau_difficulte.value
                if hasattr(question.niveau_difficulte, 'value')
                else str(question.niveau_difficulte)
            )
            if niveau_str in ExamenPublicService.TEMPS_PAR_NIVEAU:
                return ExamenPublicService.TEMPS_PAR_NIVEAU[niveau_str]
        return 60

    @staticmethod
    def _is_question_accessible_for_demo(question: Question) -> bool:
        return question.is_free or (question.is_basic and question.is_premium)

    # ------------------------------------------------------------------
    # GÉNÉRATION D'EXAMEN DÉMO (aléatoire)
    # ------------------------------------------------------------------
    @staticmethod
    async def generer_examen_demo(
        db: AsyncSession,
        id_concours: int,
        nombre_questions: int = 10,
        difficulte: Optional[str] = None,
        themes: Optional[List[str]] = None,
    ) -> ExamenResponse:

        # ============================================================
        # 🎯 Sécurisation nombre de questions
        # ============================================================
        if nombre_questions < 5 or nombre_questions > 20:
            nombre_questions = 10

        # ============================================================
        # 📥 Récupération questions (FREE uniquement)
        # ============================================================
        from services.question_service import QuestionService

        questions = await QuestionService.generate_random_questions(
            db=db,
            id_concours=id_concours,
            plan_utilisateur="free",  # 🔥 MODE DEMO = FREE
            nombre_questions=nombre_questions,
            difficulte=difficulte,
            themes=themes
        )

        if not questions:
            raise ValueError("Aucune question disponible pour ce concours en mode démo")

        # ============================================================
        # 🧠 Construction examen
        # ============================================================
        questions_examen: list[QuestionExamen] = []
        total_duree_secondes = 0

        for question in questions:

            # Récupérer réponses
            stmt = (
                select(Reponse)
                .where(Reponse.id_question == question.id_question)
                .order_by(Reponse.ordre_affichage)
            )
            result = await db.execute(stmt)
            reponses = result.scalars().all()

            if not reponses:
                continue

            # Mélange
            reponses_melangees = random.sample(reponses, len(reponses))

            reponses_examen = [
                ReponseExamen(
                    id_reponse=r.id_reponse,
                    texte_reponse=r.texte_reponse,
                    ordre_affichage=i
                )
                for i, r in enumerate(reponses_melangees, 1)
            ]

            questions_examen.append(
                QuestionExamen(
                    id_question=question.id_question,
                    enonce=question.enonce,
                    type_question=question.type_question.value,
                    reponses=reponses_examen,
                    points=1,
                    temps_suggere_secondes=question.temps_estime_secondes or 60
                )
            )

            total_duree_secondes += question.temps_estime_secondes or 60

        if not questions_examen:
            raise ValueError("Aucune question valide avec réponses")

        # ============================================================
        # 🧠 Infos concours
        # ============================================================
        stmt_concours = select(Concours).where(
            Concours.id_concours == id_concours
        )
        result_concours = await db.execute(stmt_concours)
        concours = result_concours.scalar_one_or_none()

        # ============================================================
        # ⏱️ Durée
        # ============================================================
        duree_estimee_minutes = max(1, total_duree_secondes // 60)
        # ============================================================
        # 📤 Retour
        # ============================================================
        return ExamenResponse(
            examen_uuid=str(uuid.uuid4()),
            id_concours=id_concours,
            type_concours=concours.type_concours if concours else "None",
            questions=questions_examen,
            mode=ModeExamen.DEMO,
            nombre_questions=len(questions_examen),
            duree_estimee_minutes=duree_estimee_minutes,
            timestamp_generation=datetime.now(timezone.utc),
            instructions={
                "mode": "demo",
                "niveau_acces": "free",
                "limitations": "Questions gratuites uniquement",
                "expire_in": "24h",
                "themes": themes or [],
                "difficulte": difficulte or "mixte",
            }
        )

    # ------------------------------------------------------------------
    # CORRECTION D'EXAMEN DÉMO
    # ------------------------------------------------------------------
    @staticmethod
    async def corriger_examen_demo(
        db: AsyncSession,
        examen_uuid: str,
        type_concours: str,
        reponses_utilisateur: Dict[int, Union[int, List[int]]],
        duree_secondes: int = 0,
        ordre_questions: Dict[int, int] = None  # Optionnel, pour l'ordre d'affichage
    ) -> ResultatExamenResponse:
        """
        Corrige un examen démo.
        - Récupère toutes les questions de l'examen (via l'UUID)
        - Pour chaque question, cherche la réponse utilisateur (si aucune, elle est considérée comme vide)
        - Évalue chaque question via QuestionService.evaluate_answer
        - Génère les statistiques et recommandations
        """

        # 3. Parcourir toutes les questions
        details_correction: List[DetailCorrection] = []
        score = 0
        total_questions = len(ordre_questions)

        from services.question_service import QuestionService

        for id, ordre in ordre_questions.items():
            # Récupérer la réponse utilisateur pour cette question (si présente)
            reponse_utilisateur = reponses_utilisateur.get(id)

            # Évaluer via QuestionService
            evaluation = await QuestionService.evaluate_answer(
                db=db,
                question_id=id,
                reponse_ids=reponse_utilisateur
            )

            stmt_qu = select(Question).where(Question.id_question == id)
            result = await db.execute(stmt_qu)
            question = result.scalar_one_or_none()

            # Incrémenter le score si correct
            if evaluation.get("correct"):
                score += 1

            # Récupérer les textes des réponses utilisateur
            reponses_user = []
            if reponse_utilisateur is not None:
                if isinstance(reponse_utilisateur, int):
                    stmt_ru = select(Reponse).where(Reponse.id_reponse == reponse_utilisateur)
                    result_ru = await db.execute(stmt_ru)
                    reponses_user = list(result_ru.scalars().all())
                elif isinstance(reponse_utilisateur, list) and reponse_utilisateur:
                    stmt_ru = select(Reponse).where(Reponse.id_reponse.in_(reponse_utilisateur))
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
                reponse_texte_utilisateur=texte_reponse_utilisateur,
                reponse_texte_correcte=texte_bonnes_reponses,
                est_correcte=evaluation.get("correct", False),
                explication=question.explication,
                niveau_difficulte=(
                    question.niveau_difficulte.value
                    if question.niveau_difficulte else None
                ),
                tags=list(question.tags) if question.tags else None
            )
            details_correction.append(detail)

        # 4. Calculs finaux
        pourcentage = (score / total_questions * 100) if total_questions > 0 else 0
        note_sur_20 = (pourcentage * 20) / 100

        # 5. Statistiques et recommandations
        themes_performance = await ExamenPublicService._analyser_themes_performance(details_correction)
        niveaux_performance = await ExamenPublicService._analyser_performance_par_niveau(details_correction)
        insights = await ExamenPublicService._generer_insights_detaille(details_correction)
        recommendations = await ExamenPublicService._generer_recommandations(themes_performance, details_correction)

        return ResultatExamenResponse(
            examen_uuid=examen_uuid,
            type_concours=type_concours,
            mode=ModeExamen.DEMO.value,
            score=score,
            total_questions=total_questions,
            pourcentage=round(pourcentage, 2),
            duree=format_duree(duree_secondes),
            note_sur_20=round(note_sur_20, 2),
            details_correction=details_correction,
            statistiques={
                "score_pourcentage": round(pourcentage, 2),
                "questions_correctes": score,
                "questions_incorrectes": total_questions - score,
                "themes_performance": themes_performance,
                "performance_par_niveau": niveaux_performance,
                "mode": "demo",
                "insights": insights,
                "examen_uuid": examen_uuid,
                "mode_correction": "demo",
                "ordre_total_questions": total_questions
            },
            recommendations=recommendations,
            date_soumission=datetime.now(timezone.utc)
        )

    # ------------------------------------------------------------------
    # ANALYSEURS STATISTIQUES (asynchrones mais sans DB)
    # ------------------------------------------------------------------
    @staticmethod
    async def _analyser_themes_performance(
        corrections: List[DetailCorrection]
    ) -> Dict[str, Dict]:
        themes = {}
        for correction in corrections:
            if correction.tags:
                for tag in correction.tags:
                    if tag not in themes:
                        themes[tag] = {"correctes": 0, "total": 0, "points_perdus": 0}
                    themes[tag]["total"] += 1
                    if correction.est_correcte:
                        themes[tag]["correctes"] += 1
                    else:
                        themes[tag]["points_perdus"] += 1

        for tag, stats in themes.items():
            stats["pourcentage"] = round(
                (stats["correctes"] / stats["total"]) * 100, 2
            ) if stats["total"] > 0 else 0

        return dict(sorted(themes.items(), key=lambda x: x[1]["pourcentage"]))

    @staticmethod
    async def _analyser_performance_par_niveau(
        corrections: List[DetailCorrection]
    ) -> Dict[str, Dict]:
        niveaux = {}
        for correction in corrections:
            niveau = str(correction.niveau_difficulte) if correction.niveau_difficulte else "Non spécifié"
            if niveau not in niveaux:
                niveaux[niveau] = {"correctes": 0, "total": 0, "points_perdus": 0}
            niveaux[niveau]["total"] += 1
            if correction.est_correcte:
                niveaux[niveau]["correctes"] += 1
            else:
                niveaux[niveau]["points_perdus"] += 1

        for niveau, stats in niveaux.items():
            stats["pourcentage"] = round(
                (stats["correctes"] / stats["total"]) * 100, 2
            ) if stats["total"] > 0 else 0

        return niveaux

    @staticmethod
    async def _generer_insights_detaille(
        corrections: List[DetailCorrection]
    ) -> Dict[str, Any]:
        if not corrections:
            return {}

        tags_corrects = {}
        tags_incorrects = {}
        for correction in corrections:
            if correction.est_correcte and correction.tags:
                for tag in correction.tags:
                    tags_corrects[tag] = tags_corrects.get(tag, 0) + 1
            elif not correction.est_correcte and correction.tags:
                for tag in correction.tags:
                    tags_incorrects[tag] = tags_incorrects.get(tag, 0) + 1

        points_forts = sorted(tags_corrects.items(), key=lambda x: x[1], reverse=True)[:3]
        points_faibles = sorted(tags_incorrects.items(), key=lambda x: x[1], reverse=True)[:3]

        return {
            "points_forts": [{"tag": tag, "count": count} for tag, count in points_forts],
            "points_faibles": [{"tag": tag, "count": count} for tag, count in points_faibles],
            "total_questions": len(corrections),
            "score_global": sum(1 for c in corrections if c.est_correcte)
        }

    @staticmethod
    async def _generer_recommandations(
        themes_performance: Dict[str, Dict],
        corrections: List[DetailCorrection]
    ) -> List[str]:
        recommendations = []

        for theme, stats in themes_performance.items():
            if stats.get("pourcentage", 0) < 50 and stats.get("total", 0) >= 2:
                recommendations.append(
                    f"📚 Améliorer vos connaissances en **{theme}** "
                    f"({stats['pourcentage']}% de réussite, {stats['total']} questions)"
                )

        niveaux_performance = await ExamenPublicService._analyser_performance_par_niveau(corrections)
        for niveau, stats in niveaux_performance.items():
            if stats.get("pourcentage", 0) < 40 and stats.get("total", 0) >= 1:
                recommendations.append(
                    f"🎯 Réviser les questions de niveau **{niveau}** "
                    f"({stats['pourcentage']}% de réussite)"
                )

        if not recommendations:
            score_global = sum(1 for c in corrections if c.est_correcte)
            total = len(corrections)
            pourcentage_global = (score_global / total * 100) if total > 0 else 0

            if pourcentage_global >= 80:
                recommendations.append(
                    "🏆 **Excellente performance !** Vous maîtrisez bien les sujets abordés. "
                    "Continuez à vous perfectionner avec des questions plus difficiles."
                )
            elif pourcentage_global >= 60:
                recommendations.append(
                    "👍 **Bon travail !** Votre niveau est satisfaisant. "
                    "Concentrez-vous sur vos points faibles pour progresser davantage."
                )
            else:
                recommendations.append(
                    "📖 **Continuez à vous entraîner !** Réviser régulièrement "
                    "vous aidera à améliorer vos résultats."
                )

        return recommendations[:5]

    # ------------------------------------------------------------------
    # MÉTHODES D'INFORMATION
    # ------------------------------------------------------------------
    @staticmethod
    async def get_concours_disponibles(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        type_concours: Optional[str] = None,
    ) -> List[Concours]:
        """Récupère la liste des concours avec filtres (asynchrone)"""
        stmt = select(Concours).where(Concours.est_gratuit == True)

        if type_concours:
            stmt = stmt.where(Concours.type_concours == type_concours)

        stmt = stmt.order_by(Concours.type_concours.asc()).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())
    
    @staticmethod
    async def get_session_demo_info(
        db: AsyncSession,
        session_id: int
    ) -> Optional[Dict]:
        """Récupère les informations d'une session pour la démo (questions gratuites uniquement)"""
        stmt = select(SessionConcours).where(SessionConcours.id_session == session_id)
        result = await db.execute(stmt)
        session = result.scalar_one_or_none()

        if not session:
            return None

        # Compter les questions gratuites de cette session
        stmt_count = (
            select(func.count(distinct(Question.id_question)))
            .join(SessionQuestion, Question.sessions)
            .where(
                SessionQuestion.id_session == session_id,
                Question.est_gratuit == True
            )
        )
        count_result = await db.execute(stmt_count)
        nb_questions = count_result.scalar_one()

        if nb_questions == 0:
            return None

        # Statistiques par niveau de difficulté
        stmt_niveaux = (
            select(Question.niveau_difficulte, func.count(Question.id_question))
            .join(SessionQuestion, Question.sessions)
            .where(
                SessionQuestion.id_session == session_id,
                Question.est_gratuit == True
            )
            .group_by(Question.niveau_difficulte)
        )
        result_niveaux = await db.execute(stmt_niveaux)
        niveaux_stats = {}
        for niveau, count in result_niveaux:
            niveau_str = niveau.value if hasattr(niveau, 'value') else str(niveau) if niveau else "Non spécifié"
            niveaux_stats[niveau_str] = count

        return {
            "session_id": session.id_session,
            "nom_session": getattr(session, 'nom_session', None) or f"Session {session.annee}",
            "annee": session.annee,
            "cycle_session": session.cycle_session,
            "questions_gratuites": nb_questions,
            "max_questions_demo": min(15, nb_questions),
            "duree_officielle": session.duree_minutes or 120,
            "nombre_questions_original": getattr(session, 'nombre_questions', 0) or 0,
            "statistiques": {
                "niveaux_difficulte": niveaux_stats,
                "niveau_acces": "free"
            }
        }

    @staticmethod
    async def get_questions_by_session(
        db: AsyncSession,
        session_id: int,
        limit: int = 20
    ) -> List[Dict]:
        """Récupère les questions gratuites d'une session"""
        stmt = (
            select(Question)
            .join(SessionQuestion, Question.sessions)
            .where(
                SessionQuestion.id_session == session_id,
                Question.est_gratuit == True
            )
            .limit(limit)
        )
        result = await db.execute(stmt)
        questions = list(result.scalars().all())

        output = []
        for question in questions:
            # Récupérer les réponses
            stmt_reponses = (
                select(Reponse)
                .where(Reponse.id_question == question.id_question)
            )
            result_reponses = await db.execute(stmt_reponses)
            reponses = list(result_reponses.scalars().all())

            nb_correctes = sum(1 for r in reponses if r.est_correcte)

            output.append({
                "id_question": question.id_question,
                "enonce": question.enonce,
                "type_question": question.matiere.value if hasattr(question.matiere, 'value') else str(question.matiere),
                "niveau_difficulte": question.niveau_difficulte.value if question.niveau_difficulte and hasattr(question.niveau_difficulte, 'value') else str(question.niveau_difficulte),
                "tags": question.tags or [],
                "nombre_reponses": len(reponses),
                "nombre_correctes": nb_correctes,
                "temps_estime": ExamenPublicService._get_temps_suggere(question),
                "est_gratuite": question.est_gratuit
            })

        return output

    @staticmethod
    async def generer_examen_par_session(
        db: AsyncSession,
        session_id: int,
        nombre_questions: int = 10
    ) -> ExamenResponse:
        """Génère un examen basé sur une session spécifique (questions gratuites uniquement)"""
        stmt_session = select(SessionConcours).where(SessionConcours.id_session == session_id)
        result_session = await db.execute(stmt_session)
        session = result_session.scalar_one_or_none()

        if not session:
            raise ValueError(f"Session {session_id} non trouvée")

        # Récupérer les questions gratuites de la session
        stmt_questions = (
            select(Question)
            .join(SessionQuestion, Question.sessions)
            .where(
                SessionQuestion.id_session == session_id,
                Question.est_gratuit == True
            )
            .order_by(SessionQuestion.ordre_dans_session)
        )
        result_questions = await db.execute(stmt_questions)
        questions_disponibles = list(result_questions.scalars().all())

        if not questions_disponibles:
            raise ValueError(f"Aucune question gratuite disponible pour la session {session_id}")

        # Sélection aléatoire
        if len(questions_disponibles) > nombre_questions:
            questions_selectionnees = random.sample(questions_disponibles, nombre_questions)
        else:
            questions_selectionnees = questions_disponibles

        questions_formatees = []
        for question in questions_selectionnees:
            stmt_reponses = (
                select(Reponse)
                .where(Reponse.id_question == question.id_question)
                .order_by(Reponse.ordre_affichage)
            )
            result_reponses = await db.execute(stmt_reponses)
            reponses = list(result_reponses.scalars().all())

            if not reponses:
                continue

            reponses_melangees = random.sample(reponses, len(reponses))
            reponses_examen = [
                ReponseExamen(
                    id_reponse=rep.id_reponse,
                    texte_reponse=rep.texte_reponse,
                    ordre_affichage=i
                )
                for i, rep in enumerate(reponses_melangees, 1)
            ]

            matiere = question.matiere.value if hasattr(question.matiere, 'value') else str(question.matiere)

            questions_formatees.append(
                QuestionExamen(
                    id_question=question.id_question,
                    enonce=question.enonce,
                    type_question=matiere,
                    reponses=reponses_examen,
                    points=1,
                    temps_suggere_secondes=ExamenPublicService._get_temps_suggere(question),
                    niveau_difficulte=question.niveau_difficulte.value if question.niveau_difficulte and hasattr(question.niveau_difficulte, 'value') else str(question.niveau_difficulte),
                    tags=question.tags or []
                )
            )

        if not questions_formatees:
            raise ValueError("Aucune question gratuite valide avec réponses")

        duree_estimee = sum(q.temps_suggere_secondes for q in questions_formatees) // 60

        # Statistiques de niveaux
        niveaux_stats = {}
        for q in questions_formatees:
            niveau = q.niveau_difficulte or "Non spécifié"
            niveaux_stats[niveau] = niveaux_stats.get(niveau, 0) + 1

        type_concours = "Inconnu"
        if session.concours and session.concours.type_concours:
            type_concours = (
                session.concours.type_concours.value
                if hasattr(session.concours.type_concours, 'value')
                else str(session.concours.type_concours)
            )

        return ExamenResponse(
            id_examen=str(uuid.uuid4()),
            questions=questions_formatees,
            type_concours=type_concours,
            cycle_session=session.cycle_session or "Tous cycles",
            mode=ModeExamen.ENTRAINEMENT,
            nombre_questions=len(questions_formatees),
            duree_estimee_minutes=max(1, duree_estimee),
            timestamp_generation=datetime.now(timezone.utc),
            instructions={
                "mode": "session_demo",
                "session_id": session_id,
                "session_name": getattr(session, 'nom_session', None),
                "annee": session.annee,
                "niveau_acces": "free",
                "statistiques": {
                    "niveaux_difficulte": niveaux_stats,
                    "questions_gratuites": len(questions_formatees)
                },
                "expire_in": "24h"
            }
        )

    @staticmethod
    async def get_statistiques_questions_gratuites(db: AsyncSession) -> Dict[str, Any]:
        """Statistiques sur les questions gratuites disponibles"""
        # Total
        stmt_total = select(func.count(Question.id_question)).where(Question.est_gratuit == True)
        result_total = await db.execute(stmt_total)
        total_gratuites = result_total.scalar_one()

        if total_gratuites == 0:
            return {
                "total_questions_gratuites": 0,
                "par_niveau_difficulte": {},
                "par_concours": [],
                "derniere_mise_a_jour": datetime.now(timezone.utc).isoformat()
            }

        # Par niveau de difficulté
        stmt_niveaux = (
            select(Question.niveau_difficulte, func.count(Question.id_question))
            .where(Question.est_gratuit == True)
            .group_by(Question.niveau_difficulte)
        )
        result_niveaux = await db.execute(stmt_niveaux)
        stats_niveaux = {}
        for niveau, count in result_niveaux:
            niveau_str = niveau.value if hasattr(niveau, 'value') else str(niveau) if niveau else "Non spécifié"
            stats_niveaux[niveau_str] = count

        # Par concours
        stmt_concours = (
            select(
                Concours.id_concours,
                Concours.nom_concours,
                Concours.type_concours,
                func.count(distinct(Question.id_question)).label("questions_gratuites")
            )
            .join(Concours.sessions)
            .join(SessionConcours.questions)
            .join(SessionQuestion.question)
            .where(Question.est_gratuit == True)
            .group_by(Concours.id_concours, Concours.nom_concours, Concours.type_concours)
            .order_by(func.count(distinct(Question.id_question)).desc())
            .limit(10)
        )
        result_concours = await db.execute(stmt_concours)
        concours_stats = []
        for row in result_concours:
            concours_stats.append({
                "concours": row.nom_concours or f"Concours {row.id_concours}",
                "type": row.type_concours.value if hasattr(row.type_concours, 'value') else str(row.type_concours),
                "questions_gratuites": row.questions_gratuites
            })

        return {
            "total_questions_gratuites": total_gratuites,
            "par_niveau_difficulte": stats_niveaux,
            "par_concours": concours_stats,
            "derniere_mise_a_jour": datetime.now(timezone.utc).isoformat()
        }
