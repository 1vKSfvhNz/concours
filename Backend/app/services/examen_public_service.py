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
from enums import TypeConcours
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
        type_concours: str,
        nombre_questions: int = 10,
        cycle_session: Optional[str] = None,
        niveau_difficulte: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> ExamenResponse:
        if nombre_questions < 5 or nombre_questions > 20:
            nombre_questions = 10

        # Requête de base : questions gratuites
        stmt = select(Question).distinct().where(Question.est_gratuit.is_(True))

        # Filtre par type de concours via les relations
        if type_concours:
            try:
                type_concours_enum = TypeConcours(type_concours)
                stmt = (
                    stmt
                    .join(SessionQuestion, Question.sessions)
                    .join(SessionConcours, SessionQuestion.session)
                    .join(Concours, SessionConcours.concours)
                    .where(Concours.type_concours == type_concours_enum)
                )
            except ValueError:
                # Fallback : filtre par tags
                stmt = stmt.where(Question.tags.contains([type_concours]))

        if cycle_session:
            stmt = (
                stmt
                .join(SessionQuestion, Question.sessions)
                .join(SessionConcours, SessionQuestion.session)
                .where(SessionConcours.cycle_session == cycle_session)
            )

        if niveau_difficulte:
            stmt = stmt.where(Question.niveau_difficulte == niveau_difficulte)

        if tags:
            for tag in tags:
                stmt = stmt.where(Question.tags.contains([tag]))

        stmt = stmt.limit(200)
        result = await db.execute(stmt)
        questions_disponibles = list(result.scalars().all())

        if not questions_disponibles:
            # Fallback ultime : juste questions gratuites avec tags
            stmt = select(Question).where(Question.est_gratuit.is_(True))
            if type_concours:
                stmt = stmt.where(Question.tags.contains([type_concours]))
            if tags:
                for tag in tags:
                    stmt = stmt.where(Question.tags.contains([tag]))
            result = await db.execute(stmt.limit(100))
            questions_disponibles = list(result.scalars().all())

        if not questions_disponibles:
            raise ValueError(f"Aucune question gratuite disponible pour {type_concours}")

        # Sélection aléatoire
        if len(questions_disponibles) > nombre_questions:
            questions_selectionnees = random.sample(questions_disponibles, nombre_questions)
        else:
            questions_selectionnees = questions_disponibles

        questions_formatees = []
        for question in questions_selectionnees:
            # Récupérer les réponses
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

            questions_formatees.append(
                QuestionExamen(
                    id_question=question.id_question,
                    enonce=question.enonce,
                    type_question=question.type_question.value,
                    reponses=reponses_examen,
                    points=1,
                    temps_suggere_secondes=ExamenPublicService._get_temps_suggere(question)
                )
            )

        if not questions_formatees:
            raise ValueError("Aucune question gratuite valide avec réponses disponibles")

        duree_estimee = sum(q.temps_suggere_secondes for q in questions_formatees) // 60

        return ExamenResponse(
            id_examen=str(uuid.uuid4()),
            questions=questions_formatees,
            type_concours=type_concours,
            cycle_session=cycle_session or "Tous cycles",
            mode=ModeExamen.DEMO,
            nombre_questions=len(questions_formatees),
            duree_estimee_minutes=max(1, duree_estimee),
            timestamp_generation=datetime.now(timezone.utc),
            instructions={
                "limitations": "Cet examen est une démo avec des questions gratuites uniquement. Les résultats ne seront pas sauvegardés.",
                "max_questions": len(questions_formatees),
                "expire_in": "24h",
                "niveau_acces": "free",
            }
        )

    # ------------------------------------------------------------------
    # CORRECTION D'EXAMEN DÉMO
    # ------------------------------------------------------------------
    @staticmethod
    async def corriger_examen_demo(
        db: AsyncSession,
        examen_id: str,
        reponses_utilisateur: Dict[int, Union[int, List[int]]],
        duree_secondes: int = 0
    ) -> ResultatExamenResponse:
        if not reponses_utilisateur:
            raise ValueError("Aucune réponse fournie")

        corrections = []
        score = 0
        total_questions = len(reponses_utilisateur)

        for question_id, reponse_utilisateur in reponses_utilisateur.items():
            # Récupérer la question
            stmt_q = select(Question).where(Question.id_question == question_id)
            result_q = await db.execute(stmt_q)
            question = result_q.scalar_one_or_none()

            if not question:
                continue

            # Récupérer toutes les réponses correctes
            stmt_correct = select(Reponse).where(
                Reponse.id_question == question_id,
                Reponse.est_correcte == True
            )
            result_correct = await db.execute(stmt_correct)
            reponses_correctes = list(result_correct.scalars().all())

            # Convertir la réponse utilisateur en liste
            if isinstance(reponse_utilisateur, int):
                reponses_utilisateur_ids = [reponse_utilisateur]
            else:
                reponses_utilisateur_ids = reponse_utilisateur

            # Récupérer les objets réponses utilisateur
            reponses_utilisateur_obj = []
            if reponses_utilisateur_ids:
                stmt_user = select(Reponse).where(Reponse.id_reponse.in_(reponses_utilisateur_ids))
                result_user = await db.execute(stmt_user)
                reponses_utilisateur_obj = list(result_user.scalars().all())

            reponses_correctes_ids = [rc.id_reponse for rc in reponses_correctes]

            # Vérification de la réponse
            est_correcte = False
            if isinstance(reponse_utilisateur, list) or len(reponses_correctes) > 1:
                reponses_utilisateur_set = set(reponses_utilisateur_ids)
                reponses_correctes_set = set(reponses_correctes_ids)
                est_correcte = (reponses_utilisateur_set == reponses_correctes_set)
            else:
                if reponses_utilisateur_ids and len(reponses_correctes) == 1:
                    est_correcte = (reponses_utilisateur_ids[0] == reponses_correctes_ids[0])

            if est_correcte:
                score += 1

            # Textes pour le feedback
            reponse_texte_utilisateur = ", ".join(r.texte_reponse for r in reponses_utilisateur_obj)
            reponse_texte_correcte = ", ".join(r.texte_reponse for r in reponses_correctes)

            explications = [question.explication for rc in reponses_correctes if question.explication]
            explication = ", ".join(explications) if explications else None

            corrections.append(
                DetailCorrection(
                    question_enonce=question.enonce,
                    type_question=question.type_question.value,
                    reponse_texte_utilisateur=reponse_texte_utilisateur,
                    reponse_texte_correcte=reponse_texte_correcte,
                    est_correcte=est_correcte,
                    explication=explication,
                    niveau_difficulte=question.niveau_difficulte.value if question.niveau_difficulte else None,
                    tags=question.tags or []
                )
            )

        pourcentage = (score / total_questions * 100) if total_questions > 0 else 0
        note_sur_20 = (score / total_questions * 20) if total_questions > 0 else 0

        themes_performance = await ExamenPublicService._analyser_themes_performance(corrections)
        niveaux_performance = await ExamenPublicService._analyser_performance_par_niveau(corrections)
        insights = await ExamenPublicService._generer_insights_detaille(corrections)
        recommendations = await ExamenPublicService._generer_recommandations(themes_performance, corrections)

        return ResultatExamenResponse(
            score=score,
            total_questions=total_questions,
            pourcentage=round(pourcentage, 2),
            duree=format_duree(duree_secondes),
            note_sur_20=round(note_sur_20, 2),
            details_correction=corrections,
            statistiques={
                "score_pourcentage": round(pourcentage, 2),
                "questions_correctes": score,
                "questions_incorrectes": total_questions - score,
                "themes_performance": themes_performance,
                "performance_par_niveau": niveaux_performance,
                "mode": "demo",
                "insights": insights,
                "examen_id": examen_id,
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
    async def get_concours_disponibles(db: AsyncSession) -> List[Dict]:
        """
        Liste des concours disponibles pour les démos (au moins 1 question gratuite)
        """
        stmt = (
            select(
                Concours.id_concours,
                Concours.type_concours,
                func.count(distinct(Question.id_question)).label("questions_gratuites")
            )
            .join(Concours.sessions)
            .join(SessionConcours.questions)
            .join(SessionQuestion.question)
            .where(Question.est_gratuit.is_(True))
            .group_by(Concours.id_concours, Concours.type_concours)
        )
        result = await db.execute(stmt)
        rows = result.all()

        return [
            {
                "id_concours": row.id_concours,
                "type_concours": row.type_concours.value if hasattr(row.type_concours, 'value') else str(row.type_concours),
                "questions_gratuites": row.questions_gratuites
            }
            for row in rows
        ]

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
