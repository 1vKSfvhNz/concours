from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enums.payment import PlanType, Currency, PaymentMethod, TransactionType, PaymentStatus

# ==================== SCHÉMAS ====================

class PlanBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    plan_type: PlanType = PlanType.FREE
    max_devices: int
    price: float = Field(0.0, ge=0.0)
    currency: Currency = Currency.XOF
    billing_period: str = "monthly"
    billing_cycle_days: int = Field(30, ge=1)
    max_questions: int = Field(10, ge=0)
    max_concurrent_tests: int = Field(1, ge=0)
    has_analytics: bool = False
    has_custom_branding: bool = False
    has_priority_support: bool = False
    features: List[str] = []
    is_active: bool = True
    display_order: int = 0

class PlanCreate(PlanBase):
    pass

class PlanUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    price: Optional[float] = Field(None, ge=0.0)
    is_active: Optional[bool] = None
    display_order: Optional[int] = None
    features: Optional[List[str]] = None

class PlanResponse(PlanBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class SubscriptionBase(BaseModel):
    plan_id: int
    auto_renew: bool = True
    payment_method: Optional[PaymentMethod] = None

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionUpdate(BaseModel):
    auto_renew: Optional[bool] = None
    payment_method: Optional[PaymentMethod] = None
    status: Optional[str] = None

class SubscriptionResponse(BaseModel):
    id: int
    user_id: int
    plan: PlanResponse
    start_date: datetime
    end_date: Optional[datetime] = None
    trial_end_date: Optional[datetime] = None
    canceled_at: Optional[datetime] = None
    status: str
    auto_renew: bool
    payment_method: Optional[PaymentMethod] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PaymentBase(BaseModel):
    amount: float = Field(..., gt=0.0)
    currency: Currency = Currency.XOF
    payment_method: PaymentMethod
    transaction_type: TransactionType = TransactionType.SUBSCRIPTION
    description: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}

class PaymentCreate(PaymentBase):
    subscription_id: Optional[int] = None
    plan_id: Optional[int] = None
    
    # Informations pour paiement mobile money
    mobile_number: Optional[str] = None
    otp: Optional[str] = None
    
    # Informations pour carte
    card_token: Optional[str] = None
    card_last4: Optional[str] = None
    card_brand: Optional[str] = None

class PaymentResponse(BaseModel):
    id: int
    user_id: int
    subscription_id: Optional[int] = None
    transaction_id: str
    external_id: Optional[str] = None
    amount: float
    currency: Currency
    payment_method: PaymentMethod
    transaction_type: TransactionType
    status: PaymentStatus
    card_last4: Optional[str] = None
    card_brand: Optional[str] = None
    description: Optional[str] = None
    paid_at: Optional[datetime] = None
    refunded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class InvoiceBase(BaseModel):
    amount: float = Field(..., gt=0.0)
    tax_amount: float = Field(0.0, ge=0.0)
    total_amount: float = Field(..., gt=0.0)
    currency: Currency = Currency.XOF
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None

class InvoiceCreate(InvoiceBase):
    subscription_id: Optional[int] = None
    plan_id: Optional[int] = None
    items: List[Dict[str, Any]] = []

class InvoiceResponse(BaseModel):
    id: int
    user_id: int
    subscription_id: Optional[int] = None
    plan_id: Optional[int] = None
    invoice_number: str
    amount: float
    tax_amount: float
    total_amount: float
    currency: Currency
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    due_date: Optional[datetime] = None
    status: str
    paid_at: Optional[datetime] = None
    pdf_url: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PaymentIntentRequest(BaseModel):
    """Requête pour créer une intention de paiement"""
    amount: float = Field(..., gt=0.0, description="Montant en XOF")
    currency: Currency = Currency.XOF
    payment_method: PaymentMethod
    plan_id: Optional[int] = None
    subscription_id: Optional[int] = None
    
    # Pour mobile money
    mobile_number: Optional[str] = Field(None, pattern=r'^\d{8,15}$')
    
    # Pour carte bancaire
    save_card: bool = False

class PaymentIntentResponse(BaseModel):
    """Réponse pour une intention de paiement"""
    client_secret: Optional[str] = None
    payment_intent_id: Optional[str] = None
    orange_money_url: Optional[str] = None
    moov_money_url: Optional[str] = None
    wave_payment_url: Optional[str] = None
    paypal_approval_url: Optional[str] = None
    requires_action: bool = False
    status: str
    message: str

class MobileMoneyPayment(BaseModel):
    """Paiement par mobile money"""
    provider: str = Field(..., description="orange_money ou moov_money")
    phone_number: str = Field(..., pattern=r'^\d{8,15}$')
    amount: float = Field(..., gt=0.0)
    currency: Currency = Currency.XOF
    otp: Optional[str] = Field(None, min_length=4, max_length=6)

class CardPayment(BaseModel):
    """Paiement par carte bancaire"""
    card_number: str = Field(..., pattern=r'^\d{13,19}$')
    card_exp_month: int = Field(..., ge=1, le=12)
    card_exp_year: int = Field(..., ge=2024)
    card_cvc: str = Field(..., min_length=3, max_length=4)
    card_holder_name: str
    save_card: bool = False

class RefundRequest(BaseModel):
    """Requête de remboursement"""
    payment_id: int
    amount: Optional[float] = None
    reason: Optional[str] = None

class WebhookEvent(BaseModel):
    """Événement webhook des processeurs de paiement"""
    event_type: str
    data: Dict[str, Any]
    signature: Optional[str] = None
    timestamp: datetime

class UserPaymentPreferences(BaseModel):
    """Préférences de paiement utilisateur"""
    default_payment_method: Optional[PaymentMethod] = None
    orange_money_number: Optional[str] = Field(None, pattern=r'^\d{8,15}$')
    moov_money_number: Optional[str] = Field(None, pattern=r'^\d{8,15}$')
    auto_renew_subscription: bool = True
    invoice_email: Optional[str] = None

class AddCreditsRequest(BaseModel):
    """Ajout de crédits au compte"""
    amount: float = Field(..., gt=0.0, description="Montant à créditer")
    payment_method: PaymentMethod
    currency: Currency = Currency.XOF