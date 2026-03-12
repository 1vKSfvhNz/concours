from enum import Enum

class PaymentStatus(Enum):
    """Statuts des paiements"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELED = "canceled"

class PaymentMethod(Enum):
    """Méthodes de paiement"""
    CARD = "card"
    ORANGE_MONEY = "orange_money"
    MOOV_MONEY = "moov_money"
    STRIPE = "stripe"

class PlanType(Enum):
    """Types de plans d'abonnement"""
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    CUSTOM = "custom"

class TransactionType(Enum):
    """Types de transactions"""
    SUBSCRIPTION = "subscription"
    RENEWAL = "renewal"
    UPGRADE = "upgrade"
    DOWNGRADE = "downgrade"
    ONE_TIME = "one_time"
    REFUND = "refund"

class Currency(Enum):
    """Devises supportées"""
    XOF = "XOF"
    EUR = "EUR"
    USD = "USD"
