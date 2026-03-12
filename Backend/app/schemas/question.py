# schemas/question.py
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from . import PaginatedResponse

# Import des enums communs
from enums import Matiere, NiveauDifficulte, TypeQuestion

# ==================== ENUMS ====================

class PlanMinimumEnum(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    CUSTOM = "custom"

# ==================== SCHÉMAS ====================

class ReponseBase(BaseModel):
    texte_reponse: str
    est_correcte: bool = False
    ordre_affichage: int = 0
    annee: int
    plan_minimum: Optional[PlanMinimumEnum] = PlanMinimumEnum.FREE  # Plan pour voir l'explication

class ReponseCreate(ReponseBase):
    pass

class ReponseResponse(ReponseBase):
    id_reponse: int
    id_question: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class QuestionBase(BaseModel):
    enonce: str = Field(..., min_length=5)
    matiere: Optional[Matiere] = None
    type_question: TypeQuestion = TypeQuestion.CHECKBOX
    tags: Optional[List[str]] = []
    niveau_difficulte: NiveauDifficulte = NiveauDifficulte.DEBUTANT
    temps_estime_secondes: int = Field(60, ge=10)
    explication: Optional[str] = None
    
    # Champs de niveau d'accès
    plan_minimum: PlanMinimumEnum = PlanMinimumEnum.FREE
    est_gratuit: bool = True
    
    # Champs pour statistiques
    nombre_utilisations: int = 0
    taux_reussite: float = Field(0.0, ge=0.0, le=100.0)

class QuestionCreate(QuestionBase):
    reponses: Optional[List[ReponseCreate]] = []

class QuestionUpdate(BaseModel):
    enonce: Optional[str] = Field(None, min_length=5)
    matiere: Optional[Matiere] = None
    type_question: Optional[TypeQuestion] = None
    tags: Optional[List[str]] = None
    niveau_difficulte: Optional[NiveauDifficulte] = None
    plan_minimum: Optional[PlanMinimumEnum] = None
    est_gratuit: Optional[bool] = None

class QuestionResponse(QuestionBase):
    id_question: int
    reponses: List[ReponseResponse]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
    
class SessionQuestionBase(BaseModel):
    id_session: int
    id_question: int
    ordre_dans_session: int
    points_question: int = 1
    theme_specifique: Optional[str] = None
    plan_minimum: PlanMinimumEnum = PlanMinimumEnum.FREE

class SessionQuestionCreate(SessionQuestionBase):
    pass

class SessionQuestionUpdate(BaseModel):
    ordre_dans_session: Optional[int] = None
    points_question: Optional[int] = None
    theme_specifique: Optional[str] = None
    plan_minimum: Optional[PlanMinimumEnum] = None

class SessionQuestionResponse(SessionQuestionBase):
    id_session_question: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# ==================== SCHÉMAS DE RÉPONSE PAGINÉE ====================

class PaginatedQuestionResponse(PaginatedResponse):
    data: List[QuestionResponse]
    
    model_config = ConfigDict(from_attributes=True)

# ==================== SCHÉMAS POUR FILTRAGE ====================

class QuestionFilter(BaseModel):
    matiere: Optional[Matiere] = None
    niveau_difficulte: Optional[NiveauDifficulte] = None
    plan_utilisateur: Optional[PlanMinimumEnum] = None
    tags: Optional[List[str]] = None
    est_gratuit: Optional[bool] = None
    type_question: Optional[TypeQuestion] = None
    
    model_config = ConfigDict(from_attributes=True)

class QuestionAccessCheck(BaseModel):
    question_id: int
    plan_utilisateur: str
    est_accessible: bool = False
    raison: Optional[str] = None