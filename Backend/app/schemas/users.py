# schemas/users.py
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from . import SixDigitCode
from .payment import SubscriptionResponse, PaymentResponse, InvoiceResponse


class RegistrationRequest(BaseModel):
    email: str
    username: Optional[str] = None
    full_name: Optional[str] = None
    login_code: str

class VerifyRegistration(BaseModel):
    email: str
    code: str

class Device(BaseModel):
    id: int
    name: str

class UserBase(BaseModel):
    email: EmailStr
    username: Optional[str] = None
    full_name: Optional[str] = None

class UserCreate(UserBase):
    code: SixDigitCode # type: ignore


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    current_plan_id: Optional[int] = None
    orange_money_number: Optional[str] = Field(None, pattern=r'^\d{8,15}$')
    moov_money_number: Optional[str] = Field(None, pattern=r'^\d{8,15}$')
    payment_preferences: Optional[Dict[str, Any]] = None
    billing_address: Optional[Dict[str, Any]] = None

class UserMeResponse(BaseModel):
    id: int
    email: str
    username: Optional[str]
    full_name: Optional[str]
    is_active: bool
    is_superuser: bool

    current_subscription_id: Optional[int]

    stripe_customer_id: Optional[str]
    orange_money_number: Optional[str]
    moov_money_number: Optional[str]
    payment_preferences: Dict | None
    billing_address: Dict | None

    credits: float

    has_active_subscription: bool
    subscription_end_date: Optional[datetime]
    days_remaining_subscription: Optional[int]

    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True  # ✅ obligatoire avec SQLAlchemy


class UserInDB(UserBase):
    id: int
    is_active: bool
    is_superuser: bool = False
    
    # Champs de paiement
    current_subscription_id: Optional[int] = None
    current_plan_id: Optional[int] = None
    stripe_customer_id: Optional[str] = None
    orange_money_number: Optional[str] = None
    moov_money_number: Optional[str] = None
    payment_preferences: Dict[str, Any] = Field(default_factory=dict)
    billing_address: Dict[str, Any] = Field(default_factory=dict)
    credits: float = 0.0
    
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class UserResponse(UserInDB):
    """Réponse avec données utilisateur complètes"""
    # Relations optionnelles (chargées sur demande)
    current_subscription: Optional[SubscriptionResponse] = None
    current_plan: Optional[Dict[str, Any]] = None
    abonnement_actif: bool = Field(default=False, description="Si l'utilisateur a un abonnement actif")
    date_expiration_abonnement: Optional[datetime] = None
    jours_restants_abonnement: Optional[int] = None
    
    model_config = ConfigDict(from_attributes=True)


class UserProfile(BaseModel):
    """Profil public ou minimal d'un utilisateur"""
    id: int
    username: Optional[str] = None
    full_name: Optional[str] = None
    is_active: bool
    created_at: datetime
    statistiques_public: Optional[Dict[str, Any]] = None

class UserStats(BaseModel):
    """Statistiques utilisateur pour dashboard"""
    user_id: int
    total_cours: int
    cours_termines: int
    examens_passes: int
    score_moyen: float
    temps_etude_total_minutes: int
    jours_activite: int
    badges: List[str] = []
    classement_global: Optional[int] = None


class UserPreferences(BaseModel):
    """Préférences utilisateur"""
    email_notifications: bool = True
    push_notifications: bool = True
    theme_sombre: bool = False
    langue: str = "fr"
    rappels_revision: bool = True
    frequence_rappels: str = "quotidien"  # quotidien, hebdomadaire
    objectif_quotidien_minutes: int = 60
    afficher_classement: bool = True


class UserPreferencesUpdate(BaseModel):
    """Mise à jour des préférences utilisateur"""
    email_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None
    theme_sombre: Optional[bool] = None
    langue: Optional[str] = None
    rappels_revision: Optional[bool] = None
    frequence_rappels: Optional[str] = None
    objectif_quotidien_minutes: Optional[int] = None
    afficher_classement: Optional[bool] = None


class UserCreditsUpdate(BaseModel):
    """Ajout/soustraction de crédits"""
    amount: float = Field(..., description="Montant positif pour ajouter, négatif pour retirer")
    raison: str
    reference_paiement: Optional[str] = None


class UserPaymentInfo(BaseModel):
    """Informations de paiement utilisateur"""
    methodes_enregistrees: List[Dict[str, Any]] = []
    derniers_paiements: List[Dict[str, Any]] = []
    factures_impayees: int = 0
    total_depense: float = 0.0
    prochaine_echeance: Optional[datetime] = None
    historique_abonnements: List[Dict[str, Any]] = []
