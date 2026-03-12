# schemas/cours.py
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from . import PaginatedResponse
from .question import QuestionResponse

# Import des enums
from enums import Matiere, NiveauDifficulte, NiveauConcours

# ==================== ENUMS ====================

class PlanMinimumEnum(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    CUSTOM = "custom"

# ==================== SCHÉMAS ====================

class MatiereResponse(BaseModel):
    value: str
    label: str

class CoursBase(BaseModel):
    matiere: Matiere
    titre: str = Field(..., max_length=200)
    description: Optional[str] = None
    duree_estimee_minutes: Optional[int] = None
    niveau_difficulte: NiveauDifficulte = NiveauDifficulte.DEBUTANT
    tags: Optional[List[str]] = None
    
    # Colonnes pour le système d'abonnement
    plan_minimum: PlanMinimumEnum = PlanMinimumEnum.FREE
    prix_achat_unique: float = Field(0.0, ge=0.0)
    est_gratuit: bool = True

class CoursCreate(CoursBase):
    pass

class CoursUpdate(BaseModel):
    titre: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    duree_estimee_minutes: Optional[int] = None
    tags: Optional[List[str]] = None
    niveau_difficulte: Optional[NiveauDifficulte] = None
    plan_minimum: Optional[PlanMinimumEnum] = None
    prix_achat_unique: Optional[float] = Field(None, ge=0.0)
    est_gratuit: Optional[bool] = None

class CoursResponse(CoursBase):
    id_cours: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    est_actif: bool = True
    
    model_config = ConfigDict(from_attributes=True)
    
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """Vérifie si le cours est accessible avec le plan de l'utilisateur"""
        niveaux_plans = {
            "free": 1,
            "basic": 2,
            "premium": 3,
            "enterprise": 4,
            "custom": 5
        }
        
        if self.est_gratuit:
            return True
            
        niveau_requis = niveaux_plans.get(self.plan_minimum.value.lower(), 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)
        
        return niveau_utilisateur >= niveau_requis


# ==================== SCHÉMAS ACHAT CONTENU ====================

class AchatContenuBase(BaseModel):
    type_contenu: str = Field(..., description="cours ou parcours")
    cours_id: Optional[int] = None
    parcours_id: Optional[int] = None
    payment_id: Optional[int] = None
    montant: float = Field(..., gt=0.0)
    date_expiration: Optional[datetime] = None

class AchatContenuCreate(AchatContenuBase):
    pass

class AchatContenuResponse(AchatContenuBase):
    id: int
    user_id: int
    date_achat: datetime
    est_actif: bool = True
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# ==================== SCHÉMAS COURS/PARCOURS ====================

class CoursParcoursBase(BaseModel):
    parcours_id: int
    cours_id: int
    ordre: int = 0

class CoursParcoursCreate(CoursParcoursBase):
    pass

class CoursParcoursResponse(CoursParcoursBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# ==================== SCHÉMAS PARCOURS ====================

class ParcoursBase(BaseModel):
    nom: str = Field(..., max_length=200)
    type_concours: Optional[str] = None
    niveau_concours: Optional[NiveauConcours] = None
    duree_estimee_heures: Optional[int] = None
    description: Optional[str] = None
    
    # Colonnes pour le système d'abonnement
    plan_minimum: PlanMinimumEnum = PlanMinimumEnum.FREE
    prix_achat_unique: float = Field(0.0, ge=0.0)
    est_gratuit: bool = False

class ParcoursCreate(ParcoursBase):
    cours_ids: Optional[List[int]] = []  # Liste des IDs des cours à associer

class ParcoursUpdate(BaseModel):
    nom: Optional[str] = Field(None, max_length=200)
    type_concours: Optional[str] = None
    niveau_concours: Optional[NiveauConcours] = None
    duree_estimee_heures: Optional[int] = None
    description: Optional[str] = None
    plan_minimum: Optional[PlanMinimumEnum] = None
    prix_achat_unique: Optional[float] = Field(None, ge=0.0)
    est_gratuit: Optional[bool] = None

class ParcoursResponse(ParcoursBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    est_actif: bool = True
    
    model_config = ConfigDict(from_attributes=True)
    
class ParcoursDetailResponse(ParcoursResponse):
    cours_associations: List[CoursParcoursResponse] = []
    cours: List[CoursResponse] = []  # Cours détaillés
    
    model_config = ConfigDict(from_attributes=True)

# ==================== SCHÉMAS DE RÉPONSE ====================

class PaginatedCoursResponse(PaginatedResponse):
    data: List[CoursResponse]

class CoursStats(BaseModel):
    nombre_questions_total: int
    questions_affichees: int
    page: int
    limit: int    

class CoursWithQuestions(BaseModel):
    cours: CoursResponse
    questions: List[QuestionResponse]  # Questions associées
    stats: CoursStats

class AccessCheckRequest(BaseModel):
    """Requête pour vérifier l'accès à un contenu"""
    type_contenu: str = Field(..., description="cours, parcours, question, concours")
    contenu_id: int
    plan_utilisateur: str

class AccessCheckResponse(BaseModel):
    """Réponse pour la vérification d'accès"""
    est_accessible: bool
    raison: Optional[str] = None
    plan_requis: Optional[str] = None
    options: Optional[Dict[str, Any]] = None  # Options d'achat, etc.