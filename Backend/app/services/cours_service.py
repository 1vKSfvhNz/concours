# services/cours_service.py - VERSION ASYNCHRONE
from typing import List, Optional, Dict, Any
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from models.cours import Cours
from schemas.cours import (
    ParcoursCreate, ParcoursUpdate, AchatContenuCreate
)
from enums import Matiere, NiveauDifficulte

class CoursService:

    @staticmethod
    async def get_cours(db: AsyncSession, cours_id: int) -> Optional[Cours]:
        """Récupère un cours par ID (asynchrone)"""
        stmt = select(Cours).where(Cours.id_cours == cours_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_cours_list(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        matiere: Optional[Matiere] = None,
        niveau_difficulte: Optional[NiveauDifficulte] = None,
        est_gratuit: Optional[bool] = None,
        plan_minimum: Optional[str] = None,
        est_actif: bool = True
    ) -> List[Cours]:
        """Récupère la liste des cours avec filtres (asynchrone)"""
        stmt = select(Cours)

        if matiere is not None:
            stmt = stmt.where(Cours.matiere == matiere)
        if niveau_difficulte is not None:
            stmt = stmt.where(Cours.niveau_difficulte == niveau_difficulte)
        if est_gratuit is not None:
            stmt = stmt.where(Cours.est_gratuit == est_gratuit)
        if plan_minimum:
            stmt = stmt.where(Cours.plan_minimum == plan_minimum)
        if est_actif:
            stmt = stmt.where(Cours.est_actif == True)

        stmt = stmt.order_by(Cours.titre).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def check_access(
        db: AsyncSession,
        cours_id: int,
        plan_utilisateur: str
    ) -> Dict[str, Any]:
        """Vérifie si un utilisateur a accès à un cours (asynchrone)"""
        cours = await CoursService.get_cours(db, cours_id)
        if not cours:
            return {"cours": None, "raison": "Cours non trouvé"}

        if cours.est_gratuit:
            return {
                "est_accessible": True,
                "cours": cours,
                "raison": "Cours gratuit",
                "plan_requis": None
            }

        if cours.est_accessible(plan_utilisateur):
            return {
                "est_accessible": True,
                "cours": cours,
                "raison": "Plan suffisant",
                "plan_requis": cours.plan_minimum
            }
        else:
            return {
                "est_accessible": False,
                "cours": None,
                "raison": "Plan insuffisant",
                "plan_requis": cours.plan_minimum
            }


cours_service = CoursService()