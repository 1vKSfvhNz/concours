# services/concours_service.py - VERSION ASYNCHRONE
from typing import List, Optional, Dict, Any
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from models.concours import Concours, SessionConcours
from schemas.concours import (
    ConcoursCreate, SessionConcoursCreate,
    ConcoursUpdate, SessionConcoursUpdate, SessionConcoursResponse
)
from enums import TypeConcours, NiveauConcours

class ConcoursService:

    @staticmethod
    async def create_concours(db: AsyncSession, concours_data: ConcoursCreate) -> Concours:
        """Crée un nouveau concours (asynchrone)"""
        concours = Concours(
            type_concours=concours_data.type_concours,
            niveau_concours=concours_data.niveau_concours,
            organisateur=concours_data.organisateur,
            description=concours_data.description,
            proportions_matiere=concours_data.proportions_matiere,
            plan_minimum=concours_data.plan_minimum,
            est_gratuit=concours_data.est_gratuit,
            prix_participation=concours_data.prix_participation
        )

        db.add(concours)
        await db.commit()
        await db.refresh(concours)
        return concours

    @staticmethod
    async def get_concours(db: AsyncSession, concours_id: int) -> Optional[Concours]:
        """Récupère un concours par ID (asynchrone)"""
        stmt = select(Concours).where(Concours.id_concours == concours_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_concours_list(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        type_concours: Optional[str] = None,
        est_gratuit: Optional[bool] = None,
        plan_minimum: Optional[str] = None
    ) -> List[Concours]:
        """Récupère la liste des concours avec filtres (asynchrone)"""
        stmt = select(Concours)

        if type_concours:
            stmt = stmt.where(Concours.type_concours == type_concours)
        if est_gratuit is not None:
            stmt = stmt.where(Concours.est_gratuit == est_gratuit)
        if plan_minimum:
            stmt = stmt.where(Concours.plan_minimum == plan_minimum)

        stmt = stmt.order_by(Concours.type_concours.asc()).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def update_concours(
        db: AsyncSession,
        concours_id: int,
        concours_data: ConcoursUpdate
    ) -> Optional[Concours]:
        """Met à jour un concours (asynchrone)"""
        concours = await ConcoursService.get_concours(db, concours_id)
        if not concours:
            return None

        update_data = concours_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(concours, key, value)

        await db.commit()
        await db.refresh(concours)
        return concours

    @staticmethod
    async def delete_concours(db: AsyncSession, concours_id: int) -> bool:
        """Supprime un concours (asynchrone)"""
        concours = await ConcoursService.get_concours(db, concours_id)
        if not concours:
            return False

        await db.delete(concours)
        await db.commit()
        return True

    @staticmethod
    async def check_access(
        db: AsyncSession,
        concours_id: int,
        plan_utilisateur: str
    ) -> Dict[str, Any]:
        """Vérifie si un utilisateur a accès à un concours (asynchrone)"""
        concours = await ConcoursService.get_concours(db, concours_id)
        if not concours:
            return {"est_accessible": False, "raison": "Concours non trouvé"}

        if concours.est_gratuit:
            return {"est_accessible": True, "raison": "Concours gratuit", "plan_requis": None}

        niveaux_plans = {
            "free": 1,
            "basic": 2,
            "premium": 3,
            "enterprise": 4,
            "custom": 5
        }

        niveau_requis = niveaux_plans.get(concours.plan_minimum, 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)

        if niveau_utilisateur >= niveau_requis:
            return {"est_accessible": True, "raison": "Plan suffisant", "plan_requis": concours.plan_minimum}
        else:
            return {"est_accessible": False, "raison": "Plan insuffisant", "plan_requis": concours.plan_minimum}

    @staticmethod
    async def create_session(
        db: AsyncSession,
        session_data: SessionConcoursCreate
    ) -> SessionConcours:
        """Crée une nouvelle session de concours (asynchrone)"""
        session = SessionConcours(
            id_concours=session_data.id_concours,
            annee=session_data.annee,
            id_cycle=session_data.id_cycle,
            nombre_questions=session_data.nombre_questions,
            duree_minutes=session_data.duree_minutes,
            plan_minimum=session_data.plan_minimum,
            est_gratuit=session_data.est_gratuit,
            prix_inscription=session_data.prix_inscription
        )

        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session

    @staticmethod
    async def get_session(db: AsyncSession, session_id: int) -> Optional[SessionConcours]:
        """Récupère une session par ID (asynchrone)"""
        stmt = select(SessionConcours).where(SessionConcours.id_session == session_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_sessions_by_concours(
        db: AsyncSession,
        concours_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[SessionConcoursResponse]:
        """Récupère les sessions d'un concours (asynchrone)"""
        stmt = (
            select(SessionConcours)
            .where(SessionConcours.id_concours == concours_id)
            .order_by(desc(SessionConcours.annee))
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(stmt)
        sessions = list(result.scalars().all())

        response_list = []
        for session in sessions:
            # Accès à la relation 'cycle' (chargée paresseusement)
            # En asynchrone, on doit éventuellement utiliser selectinload
            # Ici on suppose que l'attribut est chargé ou on le charge explicitement
            label_cycle = None
            if session.cycle:
                label_cycle = session.cycle.label
            response_list.append(
                SessionConcoursResponse(
                    id_session=session.id_session,
                    id_concours=session.id_concours,
                    id_cycle=session.cycle.id_cycle if session.cycle else None,
                    annee=session.annee,
                    label_cycle=label_cycle,
                    est_gratuit=session.est_gratuit,
                    prix_inscription=session.prix_inscription,
                    duree_minutes=session.duree_minutes,
                )
            )
        return response_list

    @staticmethod
    async def get_sessions_by_type_cycle(
        db: AsyncSession,
        type_concours: TypeConcours,
        id_cycle: Optional[int] = None,
        annee: Optional[int] = None,
        est_gratuit: Optional[bool] = None
    ) -> List[SessionConcours]:
        """Récupère les sessions par type et cycle (asynchrone)"""
        stmt = select(SessionConcours).join(Concours).where(
            Concours.type_concours == type_concours
        )

        if id_cycle:
            stmt = stmt.where(SessionConcours.id_cycle == id_cycle)
        if annee:
            stmt = stmt.where(SessionConcours.annee == annee)
        if est_gratuit is not None:
            stmt = stmt.where(SessionConcours.est_gratuit == est_gratuit)

        stmt = stmt.order_by(desc(SessionConcours.annee))
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def update_session(
        db: AsyncSession,
        session_id: int,
        session_data: SessionConcoursUpdate
    ) -> Optional[SessionConcours]:
        """Met à jour une session (asynchrone)"""
        session = await ConcoursService.get_session(db, session_id)
        if not session:
            return None

        update_data = session_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(session, key, value)

        await db.commit()
        await db.refresh(session)
        return session

    @staticmethod
    async def delete_session(db: AsyncSession, session_id: int) -> bool:
        """Supprime une session (asynchrone)"""
        session = await ConcoursService.get_session(db, session_id)
        if not session:
            return False

        await db.delete(session)
        await db.commit()
        return True
    
concours_service = ConcoursService()