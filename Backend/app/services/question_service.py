# services/question_service.py
from typing import List, Optional, Dict, Any, Union
from sqlalchemy import select, or_, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload
from fastapi import HTTPException
from random import sample
from math import floor

from models.cours import Cours
from models.question import Question, Reponse, SessionQuestion
from models.concours import SessionConcours, Concours
from schemas.question import ReponseBase, SessionQuestionBase
from enums import Matiere, NiveauDifficulte


class QuestionService:
    """Service pour la gestion des questions"""

    @staticmethod
    async def get_reponses_for_question(db: AsyncSession, question_id: int) -> List[Reponse]:
        """Récupérer toutes les réponses d'une question"""
        return await ReponseService.get_reponses_by_question(db, question_id)

    @staticmethod
    async def generate_random_questions(
        db: AsyncSession,
        id_concours: int,
        plan_utilisateur: str,
        nombre_questions: int,
        difficulte: Optional[str] = None,
        themes: Optional[List[str]] = None,
        exclure_questions: Optional[List[int]] = None
    ) -> List[Question]:

        # =====================================================
        # 1️⃣ Récupération concours
        # =====================================================

        stmt_concours = select(Concours).where(
            Concours.id_concours == id_concours
        )
        result_concours = await db.execute(stmt_concours)
        concours = result_concours.scalar_one_or_none()

        if not concours:
            return []

        if not concours.est_accessible(plan_utilisateur):
            return []

        proportions_matiere = concours.proportions_matiere or {}
        proportions_niveau = concours.proportions_niveau or {}

        # =====================================================
        # 2️⃣ Query de base
        # =====================================================

        stmt = select(Question)

        if proportions_matiere:
            try:
                matieres_enum = [
                    Matiere[m.upper()]
                    for m in proportions_matiere.keys()
                ]
                stmt = stmt.where(Question.matiere.in_(matieres_enum))
            except KeyError:
                pass

        if difficulte:
            try:
                stmt = stmt.where(
                    Question.niveau_difficulte ==
                    NiveauDifficulte[difficulte.upper()]
                )
            except KeyError:
                pass

        if themes:
            stmt = stmt.where(
                or_(*[Question.tags.contains([theme]) for theme in themes])
            )

        if exclure_questions:
            stmt = stmt.where(
                Question.id_question.notin_(exclure_questions)
            )

        result = await db.execute(stmt)
        all_questions = result.scalars().all()

        if not all_questions:
            return []

        # =====================================================
        # 3️⃣ Filtrage par plan
        # =====================================================

        accessibles = [
            q for q in all_questions
            if q.est_accessible(plan_utilisateur)
        ]

        if not accessibles:
            return []

        nombre_questions = min(nombre_questions, len(accessibles))

        # =====================================================
        # 4️⃣ Si pas de proportions → random simple
        # =====================================================

        if not proportions_niveau and not proportions_matiere:
            return sample(accessibles, nombre_questions)

        # =====================================================
        # 5️⃣ Construction structure niveau → matière
        # =====================================================

        structure = {}

        for q in accessibles:
            niveau = q.niveau_difficulte.value.lower()
            matiere = q.matiere.value.lower()

            structure.setdefault(niveau, {})
            structure[niveau].setdefault(matiere, [])
            structure[niveau][matiere].append(q)

        selection = []

        # =====================================================
        # 6️⃣ Calcul quotas niveau
        # =====================================================

        quotas_niveau = {}
        total_calcule = 0

        for niveau, proportion in proportions_niveau.items():
            nb = floor(nombre_questions * (proportion / 100))
            quotas_niveau[niveau.lower()] = nb
            total_calcule += nb

        # Compléter arrondi
        reste = nombre_questions - total_calcule
        niveaux_tries = sorted(
            proportions_niveau.items(),
            key=lambda x: x[1],
            reverse=True
        )

        i = 0
        while reste > 0 and niveaux_tries:
            niveau = niveaux_tries[i % len(niveaux_tries)][0].lower()
            quotas_niveau[niveau] = quotas_niveau.get(niveau, 0) + 1
            reste -= 1
            i += 1

        # =====================================================
        # 7️⃣ Sélection niveau → matière
        # =====================================================

        for niveau, quota_niveau in quotas_niveau.items():

            matieres_du_niveau = structure.get(niveau, {})
            if not matieres_du_niveau:
                continue

            if not proportions_matiere:
                pool = [
                    q for m in matieres_du_niveau.values()
                    for q in m
                ]
                selection.extend(
                    sample(pool, min(quota_niveau, len(pool)))
                )
                continue

            # Calcul quotas matière
            quotas_matiere = {}
            total_m_calc = 0

            for matiere, prop_m in proportions_matiere.items():
                nb_m = floor(quota_niveau * (prop_m / 100))
                quotas_matiere[matiere.lower()] = nb_m
                total_m_calc += nb_m

            # Compléter arrondi matière
            reste_m = quota_niveau - total_m_calc
            matieres_tries = sorted(
                proportions_matiere.items(),
                key=lambda x: x[1],
                reverse=True
            )

            j = 0
            while reste_m > 0 and matieres_tries:
                mat = matieres_tries[j % len(matieres_tries)][0].lower()
                quotas_matiere[mat] = quotas_matiere.get(mat, 0) + 1
                reste_m -= 1
                j += 1

            # Sélection réelle
            for matiere, quota_m in quotas_matiere.items():
                pool = matieres_du_niveau.get(matiere, [])
                if pool and quota_m > 0:
                    selection.extend(
                        sample(pool, min(quota_m, len(pool)))
                    )

        # =====================================================
        # 8️⃣ Compléter si manque
        # =====================================================

        if len(selection) < nombre_questions:
            restantes = list(set(accessibles) - set(selection))
            if restantes:
                selection.extend(
                    sample(
                        restantes,
                        min(nombre_questions - len(selection), len(restantes))
                    )
                )

        return selection[:nombre_questions]

    @staticmethod
    async def evaluate_answer(
        db: AsyncSession,
        question_id: int,
        reponse_ids: Union[int, List[int]]
    ) -> Dict[str, Any]:
        """Évalue si une réponse est correcte (radio ou checkbox)"""
        stmt = select(Reponse).where(
            Reponse.id_question == question_id,
            Reponse.est_correcte.is_(True)
        )
        result = await db.execute(stmt)
        bonnes_reponses = result.scalars().all()

        if not bonnes_reponses:
            return {"correct": False, "correct_reponses": []}

        bonnes_ids = {r.id_reponse for r in bonnes_reponses}

        if isinstance(reponse_ids, int):
            est_correcte = reponse_ids in bonnes_ids
        elif isinstance(reponse_ids, list):
            est_correcte = set(reponse_ids) == bonnes_ids
        else:
            est_correcte = False

        return {
            "correct": est_correcte,
            "correct_reponses": bonnes_reponses
        }

    @staticmethod
    async def get_question_with_details(db: AsyncSession, question_id: int) -> Optional[Dict[str, Any]]:
        """Récupérer une question avec tous ses détails (réponses et sessions)"""
        stmt = (
            select(Question)
            .options(
                selectinload(Question.reponses),
                selectinload(Question.sessions).selectinload(SessionQuestion.session)
            )
            .where(Question.id_question == question_id)
        )
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()

        if not question:
            return None

        sessions_info = []
        for sq in question.sessions:
            session = sq.session
            sessions_info.append({
                "session_id": session.id_session,
                "nom_session": session.nom_session,
                "annee": session.annee,
                "ordre_dans_session": sq.ordre_dans_session,
                "points_question": sq.points_question,
                "concours_nom": session.concours.nom_concours if session.concours else None
            })

        reponses_sorted = sorted(question.reponses, key=lambda x: x.ordre_affichage)

        return {
            "question": question,
            "reponses": reponses_sorted,
            "sessions": sessions_info
        }

    @staticmethod
    async def get_questions_by_cours(
        db: AsyncSession,
        cours_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[List[Question], int]:
        """
        Récupère les questions liées à un cours
        via la matière et le niveau de difficulté du cours
        """
        stmt_cours = select(Cours).where(Cours.id_cours == cours_id)
        result_cours = await db.execute(stmt_cours)
        cours = result_cours.scalar_one_or_none()

        if not cours:
            raise HTTPException(status_code=404, detail="Cours introuvable")

        base_stmt = (
            select(Question)
            .where(
                Question.matiere == cours.matiere,
                Question.niveau_difficulte == cours.niveau_difficulte
            )
            .options(selectinload(Question.reponses))
            .order_by(Question.id_question)
        )

        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        total = await db.scalar(count_stmt)

        stmt = base_stmt.offset(skip).limit(limit)
        result = await db.execute(stmt)
        questions = result.scalars().all()

        return questions, total or 0

    @staticmethod
    async def get_question_with_reponses(db: AsyncSession, question_id: int) -> Optional[Dict[str, Any]]:
        """Récupérer une question avec toutes ses réponses"""
        stmt = (
            select(Question)
            .options(selectinload(Question.reponses))
            .where(Question.id_question == question_id)
        )
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()

        if not question:
            return None

        reponses_sorted = sorted(question.reponses, key=lambda x: x.ordre_affichage)

        return {
            "question": question,
            "reponses": reponses_sorted
        }

    @staticmethod
    async def get_reponses_by_question(db: AsyncSession, question_id: int) -> Dict[str, Any]:
        """Récupérer une question avec toutes ses réponses (alias)"""
        stmt = (
            select(Question)
            .options(selectinload(Question.reponses))
            .where(Question.id_question == question_id)
        )
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()

        if not question:
            return {"reponses": []}

        reponses_sorted = sorted(question.reponses, key=lambda x: x.ordre_affichage)
        return {"reponses": reponses_sorted}

    @staticmethod
    async def search_questions(
        db: AsyncSession,
        search_term: str,
        skip: int = 0,
        limit: int = 50
    ) -> List[Question]:
        """Rechercher des questions par énoncé ou tags"""
        stmt = (
            select(Question)
            .where(
                or_(
                    Question.enonce.ilike(f"%{search_term}%"),
                    Question.tags.contains([search_term])
                )
            )
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_questions_by_tags(db: AsyncSession, tags: List[str]) -> List[Question]:
        """Récupérer les questions par tags"""
        stmt = select(Question)
        for tag in tags:
            stmt = stmt.where(Question.tags.contains([tag]))
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_questions_by_session(
        db: AsyncSession,
        session_id: int,
        include_reponses: bool = True
    ) -> List[Dict[str, Any]]:
        """Récupérer toutes les questions d'une session"""
        stmt = (
            select(SessionQuestion)
            .options(joinedload(SessionQuestion.question))
            .where(SessionQuestion.id_session == session_id)
            .order_by(SessionQuestion.ordre_dans_session)
        )
        result = await db.execute(stmt)
        session_questions = result.unique().scalars().all()

        result_list = []
        for sq in session_questions:
            question_data = {
                "session_question": sq,
                "question": sq.question
            }
            if include_reponses and sq.question:
                reponses_stmt = (
                    select(Reponse)
                    .where(Reponse.id_question == sq.id_question)
                    .order_by(Reponse.ordre_affichage)
                )
                reponses_res = await db.execute(reponses_stmt)
                reponses = reponses_res.scalars().all()
                question_data["reponses"] = reponses
            result_list.append(question_data)

        return result_list


class ReponseService:
    """Service pour la gestion des réponses"""

    @staticmethod
    async def create_reponse(db: AsyncSession, reponse_data: ReponseBase) -> Reponse:
        """Créer une nouvelle réponse"""
        stmt_question = select(Question).where(Question.id_question == reponse_data.id_question)
        result = await db.execute(stmt_question)
        question = result.scalar_one_or_none()
        if not question:
            raise ValueError(f"Question avec ID {reponse_data.id_question} n'existe pas")

        db_reponse = Reponse(
            id_question=reponse_data.id_question,
            texte_reponse=reponse_data.texte_reponse,
            est_correcte=reponse_data.est_correcte,
            ordre_affichage=reponse_data.ordre_affichage,
            annee=reponse_data.annee,
            explication=reponse_data.explication
        )
        db.add(db_reponse)
        await db.commit()
        await db.refresh(db_reponse)
        return db_reponse

    @staticmethod
    async def create_multiple_reponses(
        db: AsyncSession,
        question_id: int,
        reponses_data: List[ReponseBase]
    ) -> List[Reponse]:
        """Créer plusieurs réponses pour une question"""
        stmt_question = select(Question).where(Question.id_question == question_id)
        result = await db.execute(stmt_question)
        question = result.scalar_one_or_none()
        if not question:
            raise ValueError(f"Question avec ID {question_id} n'existe pas")

        reponses = []
        for reponse_data in reponses_data:
            reponse_data.id_question = question_id
            db_reponse = await ReponseService.create_reponse(db, reponse_data)
            reponses.append(db_reponse)
        return reponses

    @staticmethod
    async def get_reponses_by_question(
        db: AsyncSession,
        question_id: int,
        annee: Optional[int] = None
    ) -> List[Reponse]:
        """Récupérer toutes les réponses d'une question"""
        stmt = select(Reponse).where(Reponse.id_question == question_id)
        if annee:
            stmt = stmt.where(Reponse.annee == annee)
        stmt = stmt.order_by(Reponse.ordre_affichage)
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_correct_reponses(db: AsyncSession, question_id: int) -> List[Reponse]:
        """Récupérer les réponses correctes d'une question"""
        stmt = select(Reponse).where(
            and_(
                Reponse.id_question == question_id,
                Reponse.est_correcte.is_(True)
            )
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def update_reponse(
        db: AsyncSession,
        reponse_id: int,
        reponse_data: Dict[str, Any]
    ) -> Optional[Reponse]:
        """Mettre à jour une réponse"""
        stmt = select(Reponse).where(Reponse.id_reponse == reponse_id)
        result = await db.execute(stmt)
        db_reponse = result.scalar_one_or_none()
        if db_reponse:
            for key, value in reponse_data.items():
                if value is not None:
                    setattr(db_reponse, key, value)
            await db.commit()
            await db.refresh(db_reponse)
        return db_reponse

    @staticmethod
    async def delete_reponse(db: AsyncSession, reponse_id: int) -> bool:
        """Supprimer une réponse"""
        stmt = select(Reponse).where(Reponse.id_reponse == reponse_id)
        result = await db.execute(stmt)
        db_reponse = result.scalar_one_or_none()
        if db_reponse:
            await db.delete(db_reponse)
            await db.commit()
            return True
        return False

    @staticmethod
    async def reorder_reponses(db: AsyncSession, question_id: int) -> None:
        """Réordonner les réponses d'une question"""
        stmt = (
            select(Reponse)
            .where(Reponse.id_question == question_id)
            .order_by(Reponse.ordre_affichage)
        )
        result = await db.execute(stmt)
        reponses = result.scalars().all()
        for index, reponse in enumerate(reponses):
            reponse.ordre_affichage = index + 1
        await db.commit()


class SessionQuestionService:
    """Service pour la gestion des questions dans les sessions"""

    @staticmethod
    async def add_question_to_session(
        db: AsyncSession,
        session_question_data: SessionQuestionBase
    ) -> SessionQuestion:
        """Ajouter une question à une session"""
        stmt_session = select(SessionConcours).where(
            SessionConcours.id_session == session_question_data.id_session
        )
        result_s = await db.execute(stmt_session)
        session = result_s.scalar_one_or_none()
        if not session:
            raise ValueError(f"Session avec ID {session_question_data.id_session} n'existe pas")

        stmt_question = select(Question).where(
            Question.id_question == session_question_data.id_question
        )
        result_q = await db.execute(stmt_question)
        question = result_q.scalar_one_or_none()
        if not question:
            raise ValueError(f"Question avec ID {session_question_data.id_question} n'existe pas")

        # Vérifier si la question est déjà dans la session
        stmt_existing = select(SessionQuestion).where(
            and_(
                SessionQuestion.id_session == session_question_data.id_session,
                SessionQuestion.id_question == session_question_data.id_question
            )
        )
        result_e = await db.execute(stmt_existing)
        existing = result_e.scalar_one_or_none()
        if existing:
            raise ValueError("Cette question est déjà dans la session")

        db_session_question = SessionQuestion(
            id_session=session_question_data.id_session,
            id_question=session_question_data.id_question,
            ordre_dans_session=session_question_data.ordre_dans_session,
            points_question=session_question_data.points_question,
            theme_specifique=session_question_data.theme_specifique
        )
        db.add(db_session_question)
        await db.commit()
        await db.refresh(db_session_question)
        return db_session_question

    @staticmethod
    async def update_session_question(
        db: AsyncSession,
        session_question_id: int,
        update_data: Dict[str, Any]
    ) -> Optional[SessionQuestion]:
        """Mettre à jour les informations d'une question dans une session"""
        stmt = select(SessionQuestion).where(
            SessionQuestion.id_session_question == session_question_id
        )
        result = await db.execute(stmt)
        db_session_question = result.scalar_one_or_none()
        if db_session_question:
            for key, value in update_data.items():
                if value is not None:
                    setattr(db_session_question, key, value)
            await db.commit()
            await db.refresh(db_session_question)
        return db_session_question

    @staticmethod
    async def remove_question_from_session(
        db: AsyncSession,
        session_question_id: int
    ) -> bool:
        """Retirer une question d'une session"""
        stmt = select(SessionQuestion).where(
            SessionQuestion.id_session_question == session_question_id
        )
        result = await db.execute(stmt)
        db_session_question = result.scalar_one_or_none()
        if db_session_question:
            await db.delete(db_session_question)
            await db.commit()
            return True
        return False

    @staticmethod
    async def reorder_session_questions(db: AsyncSession, session_id: int) -> None:
        """Réordonner les questions dans une session"""
        stmt = (
            select(SessionQuestion)
            .where(SessionQuestion.id_session == session_id)
            .order_by(SessionQuestion.ordre_dans_session)
        )
        result = await db.execute(stmt)
        session_questions = result.scalars().all()
        for index, sq in enumerate(session_questions):
            sq.ordre_dans_session = index + 1
        await db.commit()

    @staticmethod
    async def get_session_question_details(
        db: AsyncSession,
        session_id: int,
        question_id: int
    ) -> Optional[Dict[str, Any]]:
        """Récupérer les détails d'une question spécifique dans une session"""
        stmt = (
            select(SessionQuestion)
            .options(
                joinedload(SessionQuestion.session).joinedload(SessionConcours.concours),
                joinedload(SessionQuestion.question).selectinload(Question.reponses)
            )
            .where(
                and_(
                    SessionQuestion.id_session == session_id,
                    SessionQuestion.id_question == question_id
                )
            )
        )
        result = await db.execute(stmt)
        session_question = result.unique().scalar_one_or_none()

        if not session_question:
            return None

        reponses_sorted = sorted(
            session_question.question.reponses,
            key=lambda x: x.ordre_affichage
        ) if session_question.question and session_question.question.reponses else []

        return {
            "session_question": session_question,
            "question": session_question.question,
            "reponses": reponses_sorted,
            "session": session_question.session,
            "concours": session_question.session.concours if session_question.session else None
        }