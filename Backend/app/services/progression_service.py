# services/progression_service.py
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.question import CoursQuestion
from models.progression import ProgressionCours, ResultatExamen
from enums import NiveauDifficulte
from services.payment_service import PaymentService

class ProgressionService:

    @staticmethod
    async def get_total_questions_for_cours(db: AsyncSession, cours_id: int) -> int:
        """Retourne le nombre total de questions associées à un cours."""
        stmt = select(func.count()).select_from(CoursQuestion).where(
            CoursQuestion.cours_id == cours_id
        )
        result = await db.execute(stmt)
        return result.scalar_one()

    @staticmethod
    async def create_progression(db: AsyncSession, user_id: int, cours_id: int) -> ProgressionCours:
        """Crée ou récupère une progression pour un cours."""
        stmt = select(ProgressionCours).where(
            ProgressionCours.user_id == user_id,
            ProgressionCours.cours_id == cours_id
        )
        result = await db.execute(stmt)
        progression = result.scalar_one_or_none()

        if progression:
            return progression

        # Nouvelle progression : liste vide, pourcentage = 0
        progression = ProgressionCours(
            user_id=user_id,
            cours_id=cours_id,
            pourcentage_completion=0.0,
            nb_questions_repondues=0,
            questions_repondues_ids=[],   # ✅ initialisation
            date_debut=datetime.now(timezone.utc),
            is_termine=False
        )
        db.add(progression)
        await db.commit()
        await db.refresh(progression)
        return progression

    @staticmethod
    async def update_progression(
        db: AsyncSession,
        user_id: int,
        cours_id: int,
        question_ids: List[int]   # ✅ uniquement les IDs des questions répondues
    ) -> Optional[ProgressionCours]:
        """
        Met à jour la progression d'un cours en ajoutant les identifiants
        des questions auxquelles l'utilisateur a répondu.
        Le pourcentage est automatiquement recalculé.
        """
        # Récupérer la progression existante
        stmt = select(ProgressionCours).where(
            ProgressionCours.user_id == user_id,
            ProgressionCours.cours_id == cours_id
        )
        result = await db.execute(stmt)
        progression = result.scalar_one_or_none()

        if not progression:
            return None

        # --- Fusion sans doublon ---
        current_ids = set(progression.questions_repondues_ids or [])
        current_ids.update(question_ids)
        progression.questions_repondues_ids = sorted(current_ids)
        progression.nb_questions_repondues = len(progression.questions_repondues_ids)

        # --- Recalcul automatique du pourcentage ---
        total_questions = await ProgressionService.get_total_questions_for_cours(db, cours_id)
        if total_questions > 0:
            progression.pourcentage_completion = (
                progression.nb_questions_repondues / total_questions
            ) * 100.0
        else:
            progression.pourcentage_completion = 0.0

        # --- Si toutes les questions sont répondues, marquer comme terminé ---
        if not progression.is_termine and progression.pourcentage_completion >= 99.99:
            progression.is_termine = True
            progression.date_fin = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(progression)
        return progression

    # (facultatif) Méthode utilitaire pour ajouter une seule réponse
    @staticmethod
    async def add_question_answer(
        db: AsyncSession,
        user_id: int,
        cours_id: int,
        question_id: int
    ) -> Optional[ProgressionCours]:
        """Ajoute une question à la liste des réponses et met à jour la progression."""
        return await ProgressionService.update_progression(
            db=db,
            user_id=user_id,
            cours_id=cours_id,
            question_ids=[question_id]
        )

    @staticmethod
    async def get_user_progression(db: AsyncSession, user_id: int, cours_id: Optional[int] = None) -> List[ProgressionCours]:
        """Récupère la progression d'un utilisateur"""
        stmt = select(ProgressionCours).where(ProgressionCours.user_id == user_id)

        if cours_id:
            stmt = stmt.where(ProgressionCours.cours_id == cours_id)

        stmt = stmt.order_by(desc(ProgressionCours.date_debut))
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_progression_stats(db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Récupère les statistiques de progression d'un utilisateur"""
        progressions = await ProgressionService.get_user_progression(db, user_id)

        total_cours = len(progressions)
        cours_termines = sum(1 for p in progressions if p.is_termine)
        cours_en_cours = sum(1 for p in progressions if not p.is_termine and p.pourcentage_completion > 0)

        pourcentage_moyen = (
            sum(p.pourcentage_completion for p in progressions) / total_cours
            if total_cours > 0 else 0
        )

        temps_total_etude_minutes = sum(
            p.pourcentage_completion * 60 for p in progressions
        ) / 100

        dernieres_dates = [p.date_debut for p in progressions if p.date_debut]
        derniere_activite = max(dernieres_dates) if dernieres_dates else None

        return {
            "total_cours_commences": total_cours,
            "cours_termines": cours_termines,
            "cours_en_cours": cours_en_cours,
            "pourcentage_moyen_completion": round(pourcentage_moyen, 2),
            "temps_total_etude_minutes": round(temps_total_etude_minutes, 0),
            "derniere_activite": derniere_activite
        }

    @staticmethod
    async def get_recommandations_cours(db: AsyncSession, user_id: int) -> List[Dict[str, Any]]:
        """Génère des recommandations de cours basées sur la progression"""
        from services.cours_service import CoursService

        # Récupérer les derniers résultats d'examens
        stmt = select(ResultatExamen).where(
            ResultatExamen.user_id == user_id
        ).order_by(desc(ResultatExamen.date_passage)).limit(5)
        result = await db.execute(stmt)
        resultats = result.scalars().all()

        recommandations = []

        # Si l'utilisateur n'a pas encore de résultats
        if not resultats:
            cours_intro = await CoursService.get_cours_list(
                db=db,
                niveau_difficulte=NiveauDifficulte.DEBUTANT,
                limit=3
            )
            for cours in cours_intro:
                recommandations.append({
                    "cours_id": cours.id_cours,
                    "titre": cours.titre,
                    "raison": "Cours d'introduction recommandé",
                    "priorite": "moyenne"
                })
            return recommandations

        # Logique avancée à implémenter
        return recommandations


progressionService = ProgressionService()