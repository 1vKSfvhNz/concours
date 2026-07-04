from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum

# Import des enums
from enums import TypeConcours, NiveauConcours

# ==================== ENUMS ====================

class PlanMinimumEnum(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    CUSTOM = "custom"

# ==================== SCHÉMAS CONCOURS ====================
class CycleResponse(BaseModel):
    id_cycle: int
    label: str

class ConcoursBase(BaseModel):
    type_concours: str
    niveau_concours: NiveauConcours = NiveauConcours.DIRECT
    description: Optional[str] = None
    
    # Colonnes pour le système d'abonnement
    plan_minimum: str
    est_gratuit: bool = False
    prix_participation: float = Field(0.0, ge=0.0)
    
    proportions_matiere: Optional[Dict[str, int]] = None
    proportions_niveau: Optional[Dict[str, int]] = None

class ConcoursCreate(ConcoursBase):
    pass

class ConcoursUpdate(BaseModel):
    description: Optional[str] = None
    proportions_matiere: Optional[Dict[str, int]] = None
    plan_minimum: Optional[PlanMinimumEnum] = None
    est_gratuit: Optional[bool] = None
    prix_participation: Optional[float] = Field(None, ge=0.0)

class ConcoursResponse(ConcoursBase):
    id_concours: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
    
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """Vérifie si le concours est accessible avec le plan de l'utilisateur"""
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

class ConcoursDemoResponse(BaseModel):
    total: int
    concours: List[ConcoursResponse]
    message: str
    limitations: dict

# ==================== SCHÉMAS SESSION CONCOURS ====================

class SessionConcoursBase(BaseModel):
    id_concours: int
    id_cycle: Optional[int] = None
    annee: int
    
    # Colonnes pour le système d'abonnement
    est_gratuit: bool = False
    prix_inscription: float = Field(0.0, ge=0.0)
    
    duree_minutes: Optional[int] = None

class SessionConcoursResponse(SessionConcoursBase):
    id_session: int
    label_cycle: Optional[str]
    
    model_config = ConfigDict(from_attributes=True)
    
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """Vérifie si la session est accessible avec le plan de l'utilisateur"""
        if self.est_gratuit:
            return True
            
        niveaux_plans = {
            "free": 1,
            "basic": 2,
            "premium": 3,
            "enterprise": 4,
            "custom": 5
        }
        
        niveau_requis = niveaux_plans.get(self.plan_minimum.value.lower(), 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)
        
        return niveau_utilisateur >= niveau_requis

class SessionConcoursCreate(SessionConcoursBase):
    pass

class SessionConcoursUpdate(BaseModel):
    id_cycle: Optional[int] = None
    annee: Optional[str] = None
    duree_minutes: Optional[int] = None
    plan_minimum: Optional[PlanMinimumEnum] = None
    est_gratuit: Optional[bool] = None
    prix_inscription: Optional[float] = Field(None, ge=0.0)

