# routes/question.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from math import ceil

from core.database_async import get_db
from services import auth_service
from services.question_service import QuestionService, ReponseService, SessionQuestionService
from schemas.question import QuestionResponse, PaginatedQuestionResponse
from models.users import User

question_router = APIRouter(prefix="/questions", tags=["Questions"])


@question_router.get("/{cours_id}", response_model=PaginatedQuestionResponse)
async def get_questions_by_cours(
    cours_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les questions d’un cours
    Filtrées par le niveau de difficulté du cours
    """
    questions, total = await QuestionService.get_questions_by_cours(
        db=db,
        cours_id=cours_id,
        skip=skip,
        limit=limit
    )

    page = (skip // limit) + 1
    total_pages = ceil(total / limit) if total > 0 else 1

    return {
        "data": questions,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages
    }


@question_router.get("/{question_id}", response_model=QuestionResponse)
async def get_question_by_id(
    question_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer une question par son ID
    """
    question = await QuestionService.get_question_by_id(db, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question non trouvée")

    from core.logger import get_logger
    logger = get_logger(__name__)
    logger.info(f"Utilisateur {current_user.id} a consulté la question {question_id}")

    return question


@question_router.get("/{question_id}/with-details")
async def get_question_with_details(
    question_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer une question avec tous ses détails
    """
    question = await QuestionService.get_question_with_details(db, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question non trouvée")

    from core.logger import get_logger
    logger = get_logger(__name__)
    logger.info(f"Utilisateur {current_user.id} a consulté les détails de la question {question_id}")

    return question


@question_router.get("/{question_id}/with-reponses")
async def get_question_with_reponses(
    question_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer une question avec toutes ses réponses
    """
    result = await QuestionService.get_question_with_reponses(db, question_id)
    if not result:
        raise HTTPException(status_code=404, detail="Question non trouvée")

    if not current_user.is_superuser:
        for reponse in result["reponses"]:
            reponse.est_correcte = False

    return result


@question_router.get("/search/")
async def search_questions(
    search_term: str = Query(..., min_length=2),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Rechercher des questions par énoncé ou tags
    """
    questions = await QuestionService.search_questions(
        db=db,
        search_term=search_term,
        skip=skip,
        limit=limit
    )
    return questions


@question_router.get("/by-tags/")
async def get_questions_by_tags(
    tags: str = Query(..., description="Tags séparés par des virgules"),
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les questions par tags
    """
    tags_list = [tag.strip() for tag in tags.split(",")]
    questions = await QuestionService.get_questions_by_tags(db, tags_list)
    return questions


@question_router.get("/by-session/{session_id}")
async def get_questions_by_session(
    session_id: int,
    include_reponses: bool = True,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer toutes les questions d'une session
    """
    questions = await QuestionService.get_questions_by_session(
        db=db,
        session_id=session_id,
        include_reponses=include_reponses
    )

    if not current_user.is_superuser and include_reponses:
        for question_data in questions:
            if "reponses" in question_data:
                for reponse in question_data["reponses"]:
                    reponse.est_correcte = False

    from core.logger import get_logger
    logger = get_logger(__name__)
    logger.info(f"Utilisateur {current_user.id} a consulté les questions de la session {session_id}")

    return questions


@question_router.get("/{question_id}/reponses")
async def get_reponses_by_question(
    question_id: int,
    annee: Optional[int] = None,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer toutes les réponses d'une question
    """
    reponses = await ReponseService.get_reponses_by_question(
        db=db,
        question_id=question_id,
        annee=annee
    )
    return reponses


@question_router.get("/sessions/{session_id}/questions")
async def get_questions_by_session_full(
    session_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer toutes les questions d'une session avec leurs informations
    """
    # Cette méthode n'existe pas dans le service asynchrone – nous utilisons get_questions_by_session
    questions = await QuestionService.get_questions_by_session(
        db=db,
        session_id=session_id,
        include_reponses=True
    )

    for question_data in questions:
        if "reponses" in question_data:
            for reponse in question_data["reponses"]:
                reponse.est_correcte = False

    return questions


@question_router.get("/sessions/{session_id}/questions/{question_id}/details")
async def get_session_question_details(
    session_id: int,
    question_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Récupérer les détails d'une question spécifique dans une session
    """
    details = await SessionQuestionService.get_session_question_details(db, session_id, question_id)
    if not details:
        raise HTTPException(status_code=404, detail="Question non trouvée dans cette session")

    if not current_user.is_superuser and "reponses" in details:
        for reponse in details["reponses"]:
            reponse.est_correcte = False

    return details